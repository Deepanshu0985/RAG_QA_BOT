"""
Multi-source RAG Chatbot
Supports both Spring Boot Docs and Organization PDFs
"""
import streamlit as st
import os
import sys

# Ensure we're in the right directory
APP_DIR = os.path.dirname(os.path.abspath(__file__))
os.chdir(APP_DIR)
sys.path.insert(0, APP_DIR)

from rag.qa_multi import MultiSourceQA, ask, retrieve_chunks

# Page configuration
st.set_page_config(
    page_title="Multi-Source RAG Bot",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        background: linear-gradient(90deg, #6DB33F, #1E88E5);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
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
    .source-box-org {
        background-color: #e3f2fd;
        padding: 0.8rem;
        border-radius: 8px;
        margin: 0.3rem 0;
        border-left: 3px solid #1E88E5;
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
    .category-badge {
        display: inline-block;
        padding: 0.2rem 0.5rem;
        border-radius: 4px;
        font-size: 0.7rem;
        font-weight: bold;
        margin-left: 0.5rem;
    }
    .badge-spring {
        background-color: #6DB33F;
        color: white;
    }
    .badge-org {
        background-color: #1E88E5;
        color: white;
    }
</style>
""", unsafe_allow_html=True)

# Initialize QA instance - create fresh each time to pick up new collections
def init_qa():
    """Initialize QA instance"""
    from rag.qa_multi import MultiSourceQA
    qa = MultiSourceQA()
    return qa

qa = init_qa()
available_sources = qa.get_available_sources()

# Debug: show what's available
print(f"DEBUG: Available sources = {available_sources}")

# Sidebar
with st.sidebar:
    st.markdown("## 🤖 Multi-Source RAG")
    st.markdown("---")
    
    # Data source selector
    st.markdown("### 📚 Data Source")
    
    source_options = {
        "both": "🔄 Both Sources",
        "spring": "🍃 Spring Boot Docs",
        "organization": "🏢 Organization Docs"
    }
    
    # Filter available options
    available_options = {}
    if "spring" in available_sources:
        available_options["spring"] = source_options["spring"]
    if "organization" in available_sources:
        available_options["organization"] = source_options["organization"]
    if len(available_sources) == 2:
        available_options["both"] = source_options["both"]
    
    if not available_options:
        st.warning("No data sources available. Please set up at least one source.")
        selected_source = None
    else:
        selected_source = st.radio(
            "Select source to query:",
            list(available_options.keys()),
            format_func=lambda x: available_options[x],
            index=0
        )
    
    st.markdown("---")
    st.markdown("### ℹ️ About")
    st.markdown("""
    This chatbot answers questions using:
    
    🍃 **Spring Boot Docs**  
    Official documentation for Spring Boot
    
    🏢 **Organization Docs**  
    Your organization's PDFs (brochures, courses, etc.)
    """)
    
    st.markdown("---")
    st.markdown("### ⚙️ Settings")
    show_sources = st.checkbox("Show source documents", value=True)
    
    st.markdown("---")
    st.markdown("### 📊 Data Sources Status")
    
    if "spring" in available_sources:
        spring_count = qa.spring_collection.count() if qa.spring_collection else 0
        st.success(f"🍃 Spring Docs: {spring_count} chunks")
    else:
        st.warning("🍃 Spring Docs: Not loaded")
    
    if "organization" in available_sources:
        org_count = qa.org_collection.count() if qa.org_collection else 0
        st.success(f"🏢 Org Docs: {org_count} chunks")
    else:
        st.info("🏢 Org Docs: Not loaded")
        st.caption("Add PDFs to data/org_pdfs/ and run the pipeline")
    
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
    - 📄 PyMuPDF
    """)

# Main content
st.markdown('<p class="main-header">🤖 Multi-Source Documentation Assistant</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Ask questions about Spring Boot or your organization documents</p>', unsafe_allow_html=True)

# Source indicator
if selected_source:
    source_labels = {
        "spring": "🍃 Searching Spring Boot Documentation",
        "organization": "🏢 Searching Organization Documents", 
        "both": "🔄 Searching All Sources"
    }
    st.info(source_labels.get(selected_source, ""))

# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []
    
if "sources" not in st.session_state:
    st.session_state.sources = []

# Display chat messages from history
for i, message in enumerate(st.session_state.messages):
    avatar = "🧑‍💻" if message["role"] == "user" else "🤖"
    with st.chat_message(message["role"], avatar=avatar):
        st.markdown(message["content"])
        
        # Show sources for assistant messages if enabled
        if message["role"] == "assistant" and show_sources:
            source_idx = i // 2
            if source_idx < len(st.session_state.sources):
                sources = st.session_state.sources[source_idx]
                if sources:
                    with st.expander("📚 View Source Documents", expanded=False):
                        for j, source in enumerate(sources, 1):
                            category = source.get('category', 'Unknown')
                            box_class = "source-box-org" if "Organization" in category else "source-box"
                            badge_class = "badge-org" if "Organization" in category else "badge-spring"
                            
                            st.markdown(f"""
                            <div class="{box_class}">
                                <div class="source-title">
                                    Source {j}: {source.get('source', 'Unknown')}
                                    <span class="category-badge {badge_class}">{category}</span>
                                </div>
                                <div class="source-text">{source.get('text', '')[:500]}...</div>
                            </div>
                            """, unsafe_allow_html=True)

# Example questions based on source
if not st.session_state.messages and selected_source:
    st.markdown("### 💡 Try asking:")
    col1, col2 = st.columns(2)
    
    if selected_source == "spring" or selected_source == "both":
        spring_questions = [
            "What is Spring Boot?",
            "How to configure a datasource?",
            "What are Spring Boot starters?",
        ]
        for i, q in enumerate(spring_questions):
            if col1.button(f"🍃 {q}", key=f"spring_{i}", use_container_width=True):
                st.session_state.pending_question = q
                st.rerun()
    
    if selected_source == "organization" or selected_source == "both":
        org_questions = [
            "What courses do you offer?",
            "Tell me about your organization",
            "What are the fees for courses?",
        ]
        for i, q in enumerate(org_questions):
            if col2.button(f"🏢 {q}", key=f"org_{i}", use_container_width=True):
                st.session_state.pending_question = q
                st.rerun()

# Handle pending question from example buttons
if "pending_question" in st.session_state and selected_source:
    question = st.session_state.pending_question
    del st.session_state.pending_question
    
    # Add user message
    st.session_state.messages.append({"role": "user", "content": question})
    
    with st.chat_message("user", avatar="🧑‍💻"):
        st.markdown(question)
    
    # Generate response
    with st.chat_message("assistant", avatar="🤖"):
        with st.spinner("🔍 Searching documentation..."):
            try:
                # Get sources
                sources = retrieve_chunks(question, source=selected_source)
                st.session_state.sources.append(sources)
                
                # Get answer
                answer = ask(question, source=selected_source)
                st.markdown(answer)
                
                # Show sources
                if show_sources and sources:
                    with st.expander("📚 View Source Documents", expanded=False):
                        for j, source in enumerate(sources, 1):
                            category = source.get('category', 'Unknown')
                            box_class = "source-box-org" if "Organization" in category else "source-box"
                            badge_class = "badge-org" if "Organization" in category else "badge-spring"
                            
                            st.markdown(f"""
                            <div class="{box_class}">
                                <div class="source-title">
                                    Source {j}: {source.get('source', 'Unknown')}
                                    <span class="category-badge {badge_class}">{category}</span>
                                </div>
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
placeholder_text = {
    "spring": "Ask about Spring Boot...",
    "organization": "Ask about your organization...",
    "both": "Ask anything..."
}

if selected_source:
    if prompt := st.chat_input(placeholder_text.get(selected_source, "Ask a question...")):
        # Add user message to chat history
        st.session_state.messages.append({"role": "user", "content": prompt})
        
        # Display user message
        with st.chat_message("user", avatar="🧑‍💻"):
            st.markdown(prompt)
        
        # Display assistant response
        with st.chat_message("assistant", avatar="🤖"):
            with st.spinner("🔍 Searching documentation..."):
                try:
                    # Get sources
                    sources = retrieve_chunks(prompt, source=selected_source)
                    st.session_state.sources.append(sources)
                    
                    # Get answer
                    answer = ask(prompt, source=selected_source)
                    st.markdown(answer)
                    
                    # Show sources
                    if show_sources and sources:
                        with st.expander("📚 View Source Documents", expanded=False):
                            for j, source in enumerate(sources, 1):
                                category = source.get('category', 'Unknown')
                                box_class = "source-box-org" if "Organization" in category else "source-box"
                                badge_class = "badge-org" if "Organization" in category else "badge-spring"
                                
                                st.markdown(f"""
                                <div class="{box_class}">
                                    <div class="source-title">
                                        Source {j}: {source.get('source', 'Unknown')}
                                        <span class="category-badge {badge_class}">{category}</span>
                                    </div>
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
    "Multi-Source RAG Bot"
    "</p>",
    unsafe_allow_html=True
)
