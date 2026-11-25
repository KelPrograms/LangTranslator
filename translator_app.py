from dotenv import load_dotenv
import os
import streamlit as st
import anthropic
from datetime import datetime


# Load environment variables from .env file
load_dotenv()

# Then later in the code, this will work:
api_key = os.getenv("ANTHROPIC_API_KEY")



# Page configuration
st.set_page_config(
    page_title="Agentic AI Translator",
    page_icon="🌐",
    layout="wide"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .stApp {
        background: linear-gradient(to bottom right, #EFF6FF, #EEF2FF, #FAF5FF);
    }
    .chat-message {
        padding: 1.5rem;
        border-radius: 1rem;
        margin-bottom: 1rem;
        display: flex;
        flex-direction: column;
    }
    .user-message {
        background: linear-gradient(to right, #3B82F6, #6366F1);
        color: white;
        margin-left: 20%;
    }
    .assistant-message {
        background-color: #F3F4F6;
        color: #1F2937;
        margin-right: 20%;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []

if "target_language" not in st.session_state:
    st.session_state.target_language = "Spanish"

# Available languages
LANGUAGES = [
    "Spanish", "French", "German", "Italian", "Portuguese",
    "Chinese", "Japanese", "Korean", "Arabic", "Russian",
    "Hindi", "Dutch", "Swedish", "Polish", "Turkish",
    "Greek", "Hebrew", "Thai", "Vietnamese", "Indonesian"
]

# Header
col1, col2 = st.columns([3, 1])
with col1:
    st.title("🌐 Agentic AI Translator")
    st.markdown("*Powered by Claude - Intelligent contextual translation*")

with col2:
    st.session_state.target_language = st.selectbox(
        "Target Language:",
        LANGUAGES,
        index=LANGUAGES.index(st.session_state.target_language)
    )

st.divider()

# API Key input (can also use environment variable)
api_key = os.getenv("ANTHROPIC_API_KEY")
if not api_key:
    api_key = st.sidebar.text_input("Enter Anthropic API Key:", type="password")
    if api_key:
        st.sidebar.success("API Key loaded!")
    else:
        st.sidebar.warning("Please enter your Anthropic API key to use the translator.")
        st.info("👈 Enter your API key in the sidebar to get started!")
        st.stop()

# Initialize Anthropic client
client = anthropic.Anthropic(api_key=api_key)

# Display chat messages
for message in st.session_state.messages:
    role = message["role"]
    content = message["content"]
    
    if role == "user":
        st.markdown(f"""
            <div class="chat-message user-message">
                <strong>You:</strong><br>
                {content}
            </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
            <div class="chat-message assistant-message">
                <strong>Claude Translator:</strong><br>
                {content}
            </div>
        """, unsafe_allow_html=True)

# Chat input
user_input = st.chat_input("Enter text in any language to translate...")

if user_input:
    # Add user message to chat
    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })
    
    # Display user message immediately
    st.markdown(f"""
        <div class="chat-message user-message">
            <strong>You:</strong><br>
            {user_input}
        </div>
    """, unsafe_allow_html=True)
    
    # Show spinner while translating
    with st.spinner("Translating..."):
        try:
            # Create system prompt
            system_prompt = f"""You are an expert translation assistant with deep knowledge of languages and cultures. When translating:

1. First detect the source language if not obvious
2. Provide the translation to {st.session_state.target_language}
3. Explain any important cultural context, idioms, or nuances
4. If there are multiple valid translations, mention alternatives
5. Be conversational and helpful

Format your response clearly with the translation prominent, followed by any explanations or notes."""

            # Call Claude API
            response = client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=1000,
                system=system_prompt,
                messages=[
                    {"role": msg["role"], "content": msg["content"]}
                    for msg in st.session_state.messages
                ]
            )
            
            # Extract response text
            assistant_message = response.content[0].text
            
            # Add assistant message to chat
            st.session_state.messages.append({
                "role": "assistant",
                "content": assistant_message
            })
            
            # Rerun to display new message
            st.rerun()
            
        except Exception as e:
            st.error(f"Translation error: {str(e)}")
            st.session_state.messages.append({
                "role": "assistant",
                "content": "Sorry, I encountered an error while translating. Please try again."
            })

# Sidebar with info
st.sidebar.title("ℹ️ About")
st.sidebar.markdown("""
This is an **Agentic AI Translator** that uses Claude's advanced language understanding to provide:

- 🔍 Automatic language detection
- 🌍 Contextual translations
- 💡 Cultural insights and idioms
- 🔄 Alternative translation suggestions

**Features:**
- Supports 20+ languages
- Maintains conversation context
- Explains nuances and cultural context
- Suggests multiple translation options
""")

st.sidebar.divider()

# Clear chat button
if st.sidebar.button("🗑️ Clear Chat History"):
    st.session_state.messages = []
    st.rerun()

# Export chat option
if st.session_state.messages:
    st.sidebar.divider()
    st.sidebar.markdown("### 📥 Export Chat")
    
    # Create export text
    export_text = f"Translation Chat - {datetime.now().strftime('%Y-%m-%d %H:%M')}\n"
    export_text += f"Target Language: {st.session_state.target_language}\n"
    export_text += "=" * 50 + "\n\n"
    
    for msg in st.session_state.messages:
        role = "You" if msg["role"] == "user" else "Claude"
        export_text += f"{role}:\n{msg['content']}\n\n"
    
    st.sidebar.download_button(
        label="Download Chat",
        data=export_text,
        file_name=f"translation_chat_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
        mime="text/plain"
    )

# Footer
st.sidebar.divider()
st.sidebar.markdown("---")
st.sidebar.caption("Built with Streamlit & Claude API")