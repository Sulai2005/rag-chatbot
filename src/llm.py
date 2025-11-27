import google.generativeai as genai
from openai import OpenAI
from typing import List, Dict, Optional, Any
import mimetypes
from .logger import setup_logging
from .config import Config

logger = setup_logging()

class LLMProvider:
    def generate_response(self, history: List[Dict[str, str]], prompt: str, file_obj=None) -> str:
        raise NotImplementedError

    def upload_file(self, file_path: str, mime_type: str = None) -> Any:
        raise NotImplementedError

class GeminiProvider(LLMProvider):
    def __init__(self, api_key: str, model_name: str):
        self.model_name = model_name
        try:
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel(model_name)
        except Exception as e:
            logger.error(f"Failed to initialize GeminiProvider: {e}")
            raise

    def upload_file(self, file_path: str, mime_type: str = None):
        logger.debug(f"Uploading file to Gemini: {file_path}")
        if not mime_type:
            mime_type, _ = mimetypes.guess_type(file_path)
        return genai.upload_file(file_path, mime_type=mime_type)

    def generate_response(self, history: List[Dict[str, str]], prompt: str, file_obj=None) -> str:
        gemini_history = []
        for msg in history:
            role = "user" if msg['role'] == "user" else "model"
            parts = msg['parts'] if isinstance(msg['parts'], list) else [msg['parts']]
            gemini_history.append({"role": role, "parts": parts})

        chat = self.model.start_chat(history=gemini_history)
        if file_obj:
            response = chat.send_message([prompt, file_obj])
        else:
            response = chat.send_message(prompt)
        return response.text

class OpenAICompatibleProvider(LLMProvider):
    def __init__(self, api_key: str, base_url: str, model_name: str):
        self.client = OpenAI(api_key=api_key, base_url=base_url)
        self.model_name = model_name

    def upload_file(self, file_path: str, mime_type: str = None):
        logger.warning("File upload not supported for OpenAI compatible providers yet.")
        return None

    def generate_response(self, history: List[Dict[str, str]], prompt: str, file_obj=None) -> str:
        messages = []
        for msg in history:
            content = msg['parts'][0] if isinstance(msg['parts'], list) else msg['parts']
            messages.append({"role": msg['role'], "content": content})
        
        messages.append({"role": "user", "content": prompt})

        if file_obj:
            logger.warning("File attachment ignored for OpenAI provider.")

        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=messages
        )
        return response.choices[0].message.content

class LLMService:
    def __init__(self):
        self.provider = None
        self.current_model = "gemini-1.5-flash"
        self._set_provider(self.current_model)

    def _set_provider(self, model_name: str):
        self.current_model = model_name
        if "gemini" in model_name:
            if not Config.GEMINI_API_KEY:
                 logger.warning("Gemini API Key missing")
            self.provider = GeminiProvider(Config.GEMINI_API_KEY, model_name)
        elif "gpt" in model_name or "anthropic" in model_name or "meta" in model_name or "mistral" in model_name:
             # Heuristic for OpenRouter/Groq - can be refined
             if Config.OPENROUTER_API_KEY:
                 self.provider = OpenAICompatibleProvider(Config.OPENROUTER_API_KEY, "https://openrouter.ai/api/v1", model_name)
             elif Config.GROQ_API_KEY:
                  self.provider = OpenAICompatibleProvider(Config.GROQ_API_KEY, "https://api.groq.com/openai/v1", model_name)
             else:
                 logger.error("No API key for OpenRouter or Groq")
                 raise ValueError("Missing API Key for external provider")
        else:
            # Default to Gemini if unknown, or handle error
            self.provider = GeminiProvider(Config.GEMINI_API_KEY, "gemini-1.5-flash")

    def set_model(self, model_name: str):
        logger.info(f"Switching model to: {model_name}")
        self._set_provider(model_name)

    def list_models(self) -> List[str]:
        models = []
        # Gemini Models
        if Config.GEMINI_API_KEY:
            try:
                genai.configure(api_key=Config.GEMINI_API_KEY)
                for m in genai.list_models():
                    if 'generateContent' in m.supported_generation_methods:
                        models.append(m.name.replace("models/", ""))
            except Exception:
                pass
        
        # Add some popular OpenRouter/Groq models manually for now
        models.extend(["meta-llama/llama-3-8b-instruct", "mistralai/mistral-7b-instruct", "gpt-3.5-turbo"])
        return models

    def upload_file(self, file_path: str):
        return self.provider.upload_file(file_path)

    def generate_response(self, history: List[Dict[str, str]], prompt: str, file_obj=None) -> str:
        return self.provider.generate_response(history, prompt, file_obj)
