import streamlit as st
from rag.qa import ask, retrieve_chunks

# Page configuration
st.set_page_config(
    page_title="Spring Boot Docs RAG Bot",
    page_icon="🍃",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #6DB33F;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.1rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .stChatMessage {
        padding: 1rem;
        border-radius: 10px;
    }
    .source-box {
        background-color: #f0f2f6;
        padding: 0.8rem;
        border-radius: 8px;
        margin: 0.3rem 0;
        border-left: 3px solid #6DB33F;
    }
    .source-title {
        font-weight: bold;
        color: #333;
        margin-bottom: 0.3rem;
    }
    .source-text {
        font-size: 0.85rem;
        color: #555;
    }
</style>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.image("https://spring.io/img/projects/spring-boot.svg", width=80)
    st.markdown("## 🍃 Spring Boot RAG")
    st.markdown("---")
    
    st.markdown("### ℹ️ About")
    st.markdown("""
    This chatbot answers questions about **Spring Boot** 
    using Retrieval-Augmented Generation (RAG).
    
    It searches through the official Spring Boot 
    documentation to provide accurate answers.
    """)
    
    st.markdown("---")
    st.markdown("### ⚙️ Settings")
    show_sources = st.checkbox("Show source documents", value=True)
    
    st.markdown("---")
    st.markdown("### 📊 Stats")
    if "messages" in st.session_state:
        user_msgs = len([m for m in st.session_state.messages if m["role"] == "user"])
        st.metric("Questions Asked", user_msgs)
    
    st.markdown("---")
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.sources = []
        st.rerun()
    
    st.markdown("---")
    st.markdown("### 🛠️ Powered By")
    st.markdown("""
    - 🦙 Ollama (LLM)
    - 🔍 ChromaDB
    - 🎯 nomic-embed-text
    - ⚡ FastAPI
    """)

# Main content
st.markdown('<p class="main-header">🍃 Spring Boot Documentation Assistant</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Ask questions about Spring Boot and get answers from official documentation</p>', unsafe_allow_html=True)

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []
    
if "sources" not in st.session_state:
    st.session_state.sources = []

# Display chat messages from history
for i, message in enumerate(st.session_state.messages):
    with st.chat_message(message["role"], avatar="🧑‍💻" if message["role"] == "user" else "🍃"):
        st.markdown(message["content"])
        
        # Show sources for assistant messages if enabled
        if message["role"] == "assistant" and show_sources and i < len(st.session_state.sources):
            sources = st.session_state.sources[i // 2] if i // 2 < len(st.session_state.sources) else []
            if sources:
                with st.expander("📚 View Source Documents", expanded=False):
                    for j, source in enumerate(sources, 1):
                        st.markdown(f"""
                        <div class="source-box">
                            <div class="source-title">Source {j}: {source.get('source', 'Unknown')}</div>
                            <div class="source-text">{source.get('text', '')[:500]}...</div>
                        </div>
                        """, unsafe_allow_html=True)

# Example questions
if not st.session_state.messages:
    st.markdown("### 💡 Try asking:")
    col1, col2 = st.columns(2)
    
    example_questions = [
        "What is Spring Boot?",
        "How to configure a datasource?",
        "What are Spring Boot starters?",
        "How to enable actuator endpoints?",
        "What is auto-configuration?",
        "How to externalize configuration?"
    ]
    
    for i, question in enumerate(example_questions):
        col = col1 if i % 2 == 0 else col2
        if col.button(f"❓ {question}", key=f"example_{i}", use_container_width=True):
            st.session_state.pending_question = question
            st.rerun()

# Handle pending question from example buttons
if "pending_question" in st.session_state:
    question = st.session_state.pending_question
    del st.session_state.pending_question
    
    # Add user message
    st.session_state.messages.append({"role": "user", "content": question})
    
    with st.chat_message("user", avatar="🧑‍💻"):
        st.markdown(question)
    
    # Generate response
    with st.chat_message("assistant", avatar="🍃"):
        with st.spinner("🔍 Searching documentation..."):
            try:
                # Get sources
                sources = retrieve_chunks(question)
                st.session_state.sources.append(sources)
                
                # Get answer
                answer = ask(question)
                st.markdown(answer)
                
                # Show sources
                if show_sources and sources:
                    with st.expander("📚 View Source Documents", expanded=False):
                        for j, source in enumerate(sources, 1):
                            st.markdown(f"""
                            <div class="source-box">
                                <div class="source-title">Source {j}: {source.get('source', 'Unknown')}</div>
                                <div class="source-text">{source.get('text', '')[:500]}...</div>
                            </div>
                            """, unsafe_allow_html=True)
                
                st.session_state.messages.append({"role": "assistant", "content": answer})
                
            except Exception as e:
                error_msg = f"❌ Error: {str(e)}\n\nMake sure Ollama is running with the required models."
                st.error(error_msg)
                st.session_state.messages.append({"role": "assistant", "content": error_msg})
                st.session_state.sources.append([])

# Chat input
if prompt := st.chat_input("Ask about Spring Boot..."):
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    # Display user message
    with st.chat_message("user", avatar="🧑‍💻"):
        st.markdown(prompt)
    
    # Display assistant response
    with st.chat_message("assistant", avatar="🍃"):
        with st.spinner("🔍 Searching documentation..."):
            try:
                # Get sources
                sources = retrieve_chunks(prompt)
                st.session_state.sources.append(sources)
                
                # Get answer
                answer = ask(prompt)
                st.markdown(answer)
                
                # Show sources
                if show_sources and sources:
                    with st.expander("📚 View Source Documents", expanded=False):
                        for j, source in enumerate(sources, 1):
                            st.markdown(f"""
                            <div class="source-box">
                                <div class="source-title">Source {j}: {source.get('source', 'Unknown')}</div>
                                <div class="source-text">{source.get('text', '')[:500]}...</div>
                            </div>
                            """, unsafe_allow_html=True)
                
                # Add assistant response to chat history
                st.session_state.messages.append({"role": "assistant", "content": answer})
                
            except Exception as e:
                error_msg = f"❌ Error: {str(e)}\n\nMake sure Ollama is running with the required models."
                st.error(error_msg)
                st.session_state.messages.append({"role": "assistant", "content": error_msg})
                st.session_state.sources.append([])

# Footer
st.markdown("---")
st.markdown(
    "<p style='text-align: center; color: #888; font-size: 0.8rem;'>"
    "Built with ❤️ using Streamlit, Ollama, and ChromaDB | "
    "Spring Boot Documentation RAG Bot"
    "</p>",
    unsafe_allow_html=True
)
