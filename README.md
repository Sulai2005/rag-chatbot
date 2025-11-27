# Gemini Chatbot with Memory & File Search

A modular, multi-provider chatbot application built with Python. It features persistent memory, file upload capabilities (Google File API), and support for multiple LLM providers (Google Gemini, OpenRouter, Groq). Available as both a **Web App (Streamlit)** and a **CLI Tool**.

## Features

-   **Multi-Provider Support**: Seamlessly switch between Google Gemini, OpenRouter, and Groq models.
-   **Persistent Memory**: All chat sessions are stored locally in a SQLite database (`chatbot.db`).
-   **File Search**: Upload files (PDF, TXT, CSV, Images) to Gemini and chat about their content.
-   **Session Management**:
    -   **Auto-Titling**: Sessions are automatically named based on the first message.
    -   **History**: View and load past conversations.
    -   **Delete**: Remove unwanted sessions.
-   **Dual Interfaces**:
    -   **Web UI**: Built with Streamlit for a responsive experience.
    -   **CLI**: Built with Rich for a beautiful terminal experience.

## Quickstart

See [QUICKSTART.md](QUICKSTART.md) for a fast setup guide.

## Installation

1.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
2.  **Configure Environment**:
    Create a `.env` file and add your keys:
    ```env
    GEMINI_API_KEY=your_key
    OPENROUTER_API_KEY=your_key (optional)
    GROQ_API_KEY=your_key (optional)
    ```

## Usage

### Web Interface (Streamlit)
```bash
streamlit run app.py
```
-   **Sidebar**: Manage history (Load/Delete).
-   **Chat Controls**: Expand to select models or upload files.

### Terminal Interface (CLI)
```bash
python main.py
```
-   **Commands**:
    -   `/attach <path>`: Attach a file to the next message.
    -   `/model <name>`: Switch the active model.
    -   `/clear`: Clear current session history.
    -   `/exit`: Return to main menu.

## Project Structure

```
.
├── app.py              # Streamlit Web Application
├── main.py             # Rich CLI Application
├── requirements.txt    # Dependencies
├── .env                # API Keys (Excluded from git)
├── chatbot.db          # SQLite Database (Excluded from git)
└── src/
    ├── chatbot.py      # Core Chat Logic
    ├── config.py       # Config Manager
    ├── llm.py          # LLM Service (Gemini/OpenAI)
    ├── logger.py       # Logging Setup
    └── storage.py      # Database Handler
```

## Troubleshooting

-   **404 Model Not Found**: Ensure you have selected a valid model.
-   **File Upload Error**: Only supported for Gemini models.
-   **Quota Exceeded**: Wait a few moments if you hit API rate limits.
