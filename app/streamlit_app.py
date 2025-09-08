import os
import sys
import streamlit as st
from pathlib import Path
import json
from dotenv import load_dotenv
from streamlit_chat import message as st_message

# Add the parent directory to the path
sys.path.append(str(Path(__file__).parent.parent))

# Load environment variables
load_dotenv()

# Import our simple retriever
from app.simple_retriever import SimpleRetriever

# Set page config
st.set_page_config(
    page_title="Mini RAG Chat",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main {
        max-width: 1200px;
        padding: 2rem;
    }
    .stTextInput input {
        font-size: 1.1rem;
        padding: 0.8rem;
    }
    .stButton>button {
        width: 100%;
        padding: 0.8rem;
        font-size: 1.1rem;
        background-color: #4CAF50;
        color: white;
    }
    .stButton>button:hover {
        background-color: #45a049;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'history' not in st.session_state:
    st.session_state.history = []

# Initialize retriever
@st.cache_resource
def load_retriever():
    return SimpleRetriever()

retriever = load_retriever()

def generate_response(prompt, context):
    """Generate a simple response based on the context."""
    if context:
        return f"Based on the documents I found, here's what I can tell you:\n\n{context[:500]}..."
    else:
        return "I don't have enough information to answer that question."

def main():
    st.title("🤖 Mini RAG Chat")
    st.markdown("Ask questions about your documents using natural language!")
    
    # Sidebar
    with st.sidebar:
        st.header("About")
        st.markdown("""
        This is a local RAG (Retrieval-Augmented Generation) application that allows you to ask questions about your documents.
        
        - Uses local processing (no API keys required)
        - Processes .txt and .md files
        - Completely private and offline
        """)
        
        st.markdown("---")
        st.markdown("### Document Status")
        if hasattr(retriever, 'documents') and retriever.documents:
            st.success(f"✅ {len(retriever.documents)} documents loaded")
        else:
            st.warning("⚠️ No documents found. Add some documents to the 'docs' folder and process them first.")
        
        # Add document uploader
        st.markdown("---")
        st.markdown("### Upload Documents")
        uploaded_files = st.file_uploader(
            "Upload text or markdown files",
            type=["txt", "md"],
            accept_multiple_files=True
        )
        
        if uploaded_files:
            for uploaded_file in uploaded_files:
                # Save uploaded file to docs directory
                docs_dir = Path("docs")
                docs_dir.mkdir(exist_ok=True)
                file_path = docs_dir / uploaded_file.name
                
                with open(file_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())
                
                st.success(f"Saved {uploaded_file.name} to {file_path}")
    
    # Chat interface
    for i, chat in enumerate(st.session_state.history):
        if chat["is_user"]:
            st_message(chat["message"], is_user=True, key=f"user_{i}")
        else:
            st_message(chat["message"], is_user=False, key=f"bot_{i}")
    
    # Input area
    user_input = st.text_input(
        "Ask a question about your documents:",
        key="user_input",
        placeholder="Type your question here...",
        label_visibility="collapsed"
    )
    
    col1, col2 = st.columns([4, 1])
    
    with col1:
        if st.button("Send"):
            if user_input.strip():
                # Add user message to history
                st.session_state.history.append({"message": user_input, "is_user": True})
                
                # Get context from retriever
                results = retriever.search(user_input, k=3)
                context = "\n\n".join([doc['text'] for doc in results])
                
                # Generate response
                with st.spinner("Thinking..."):
                    response = generate_response(user_input, context)
                    
                    # Add sources
                    if results:
                        sources = [
                            f"📄 {doc.get('metadata', {}).get('source', 'Unknown')}"
                            for doc in results
                        ]
                        response += "\n\n**Sources:**\n" + "\n".join(sources)
                    
                    st.session_state.history.append({"message": response, "is_user": False})
                    
                    # Rerun to update the chat
                    st.rerun()
    
    with col2:
        if st.button("Clear Chat"):
            st.session_state.history = []
            st.rerun()

if __name__ == "__main__":
    main()