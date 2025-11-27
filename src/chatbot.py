from .storage import Storage
from .llm import LLMService
from .config import Config
from .logger import setup_logging

logger = setup_logging()

class ChatManager:
    def __init__(self):
        logger.info("Initializing ChatManager...")
        Config.validate()
        self.storage = Storage(Config.DB_PATH)
        self.llm = LLMService()
        self.current_session_id = None
        logger.info("ChatManager initialized.")

    def get_available_models(self):
        return self.llm.list_models()

    def set_model(self, model_name: str):
        self.llm.set_model(model_name)

    def clear_current_session(self):
        if self.current_session_id:
            logger.info(f"Clearing session: {self.current_session_id}")
            self.storage.clear_session(self.current_session_id)

    def delete_session(self, session_id: int):
        logger.info(f"Deleting session: {session_id}")
        self.storage.delete_session(session_id)
        if self.current_session_id == session_id:
            self.current_session_id = None

    def start_new_session(self, title: str = "New Chat"):
        logger.info(f"Starting new session: {title}")
        self.current_session_id = self.storage.create_session(title)
        return self.current_session_id

    def load_session(self, session_id: int):
        logger.info(f"Loading session: {session_id}")
        self.current_session_id = session_id

    def list_sessions(self):
        return self.storage.list_sessions()

    def _generate_title(self, message: str) -> str:
        try:
            prompt = f"Generate a short, concise title (max 5 words) for a chat that starts with this message: '{message}'. Do not use quotes."
            title = self.llm.generate_response([], prompt)
            return title.strip()
        except Exception as e:
            logger.error(f"Failed to generate title: {e}")
            return "New Chat"

    def send_message(self, message: str, file_path: str = None) -> str:
        if not self.current_session_id:
            logger.warning("Attempted to send message without active session.")
            raise ValueError("No active session. Please start or load a session.")

        logger.debug(f"Sending message in session {self.current_session_id}")

        # 1. Retrieve current history
        history = self.storage.get_history(self.current_session_id)

        # 2. Auto-Title if first message
        if not history:
            new_title = self._generate_title(message)
            logger.info(f"Auto-titling session {self.current_session_id} to: {new_title}")
            self.storage.update_session_title(self.current_session_id, new_title)

        # 3. Handle File Upload if present
        file_obj = None
        if file_path:
            logger.info(f"Processing file upload: {file_path}")
            file_obj = self.llm.upload_file(file_path)

        # 4. Get response from LLM
        response_text = self.llm.generate_response(history, message, file_obj)

        # 5. Save User Message
        msg_content = f"[File Uploaded] {message}" if file_path else message
        self.storage.save_message(self.current_session_id, "user", msg_content)

        # 6. Save Assistant Message
        self.storage.save_message(self.current_session_id, "assistant", response_text)

        return response_text
