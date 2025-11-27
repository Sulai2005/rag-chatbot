# Quickstart Guide

Get up and running with the Gemini Chatbot in under 5 minutes.

## 1. Prerequisites
- **Python 3.8+** installed.
- **API Key**: Get a [Google Gemini API Key](https://aistudio.google.com/).

## 2. Installation

```bash
# Clone the repo (if you haven't already)
# git clone <repo-url>
# cd test-chatbot-with-google-file

# Create a virtual environment (Optional but recommended)
python -m venv venv
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## 3. Configuration

1.  Copy the example environment file:
    ```bash
    cp .env.example .env
    # On Windows Command Prompt: copy .env.example .env
    ```
2.  Open `.env` and paste your API Key:
    ```env
    GEMINI_API_KEY=your_actual_api_key_here
    ```

## 4. Run the Chatbot

**Option A: Web Interface (Streamlit)**
Best for a visual experience with easy file uploads.
```bash
streamlit run app.py
```

**Option B: Terminal Interface (CLI)**
Best for quick, text-based interaction.
```bash
python main.py
```

## 5. Basic Usage
- **New Chat**: Start a fresh conversation.
- **Upload File**:
    - **Web**: Use the "Chat Controls" expander.
    - **CLI**: Type `/attach path/to/file.pdf`.
- **Switch Model**:
    - **Web**: Use the dropdown in "Chat Controls".
    - **CLI**: Type `/model gemini-1.5-flash`.
