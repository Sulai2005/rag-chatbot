import streamlit as st
import os
import tempfile
from src.chatbot import ChatManager
from src.logger import setup_logging

# Setup logging
logger = setup_logging()

# Page Config
st.set_page_config(page_title="Gemini Chatbot", page_icon="🤖", layout="wide")

# Initialize ChatManager
if "chat_manager" not in st.session_state:
    try:
        st.session_state.chat_manager = ChatManager()
    except ValueError as e:
        st.error(f"Configuration Error: {e}")
        st.stop()

# Initialize Session State
if "current_session_id" not in st.session_state:
    st.session_state.current_session_id = None

# Sidebar: Session Management
with st.sidebar:
    st.title("History")
    
    if st.button("New Chat", use_container_width=True):
        session_id = st.session_state.chat_manager.start_new_session("New Chat")
        st.session_state.current_session_id = session_id
        st.rerun()

    if st.button("Clear Current Chat", type="primary", use_container_width=True):
        st.session_state.chat_manager.clear_current_session()
        st.rerun()

    st.divider()
    
    sessions = st.session_state.chat_manager.list_sessions()
    for s in sessions:
        col1, col2 = st.columns([0.8, 0.2])
        with col1:
            if st.button(f"{s['title']}", key=f"load_{s['id']}", use_container_width=True):
                st.session_state.current_session_id = s['id']
                st.session_state.chat_manager.load_session(s['id'])
                st.rerun()
        with col2:
            if st.button("🗑️", key=f"del_{s['id']}", help="Delete Session"):
                st.session_state.chat_manager.delete_session(s['id'])
                if st.session_state.current_session_id == s['id']:
                    st.session_state.current_session_id = None
                st.rerun()

# Main Chat Area
if not st.session_state.current_session_id:
    st.info("Please start a new chat or select an existing one from the sidebar.")
else:
    # Display Chat History
    history = st.session_state.chat_manager.storage.get_history(st.session_state.current_session_id)
    
    for msg in history:
        role = "user" if msg['role'] == "user" else "assistant"
        with st.chat_message(role):
            st.markdown(msg['parts'][0])

    # Chat Controls (Model & File)
    with st.expander("Chat Controls (Model & Files)", expanded=False):
        col1, col2 = st.columns(2)
        
        with col1:
            available_models = st.session_state.chat_manager.get_available_models()
            default_index = 0
            if "gemini-1.5-flash" in available_models:
                default_index = available_models.index("gemini-1.5-flash")
            
            selected_model = st.selectbox(
                "Select Model", 
                available_models, 
                index=default_index,
                key="model_selector"
            )
            if selected_model:
                st.session_state.chat_manager.set_model(selected_model)

        with col2:
            uploaded_file = st.file_uploader("Upload a file", type=['txt', 'pdf', 'csv', 'png', 'jpg'], label_visibility="collapsed")

    # Chat Input
    if prompt := st.chat_input("Type your message here..."):
        # Display User Message
        with st.chat_message("user"):
            st.markdown(prompt)
            if uploaded_file:
                st.markdown(f"*[Uploaded: {uploaded_file.name}]*")

        # Process Message
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    file_path = None
                    if uploaded_file:
                        # Save uploaded file to temp
                        with tempfile.NamedTemporaryFile(delete=False, suffix=f"_{uploaded_file.name}") as tmp_file:
                            tmp_file.write(uploaded_file.getvalue())
                            file_path = tmp_file.name
                    
                    response = st.session_state.chat_manager.send_message(prompt, file_path)
                    st.markdown(response)
                    
                    # Cleanup temp file
                    if file_path:
                        os.remove(file_path)
                        
                except Exception as e:
                    st.error(f"Error: {e}")
        
        # Rerun to update history
        st.rerun()
