import streamlit as st
import os
import base64
import io
from text_processor import TextProcessor
from audio_utils import AudioProcessor

# Initialize processors
@st.cache_resource
def get_processors():
    return TextProcessor(), AudioProcessor()

def main():
    st.set_page_config(
        page_title="EchoVerse - AI Audiobook Creator",
        page_icon="🎧",
        layout="wide"
    )
    
    # Header
    st.title("🎧 EchoVerse")
    st.subheader("AI-Powered Audiobook Creation Tool")
    st.markdown("Transform your text into expressive, downloadable audio content with tone adaptation")
    
    # Initialize processors
    text_processor, audio_processor = get_processors()
    
    # Initialize session state
    if 'original_text' not in st.session_state:
        st.session_state.original_text = ""
    if 'rewritten_text' not in st.session_state:
        st.session_state.rewritten_text = ""
    if 'audio_data' not in st.session_state:
        st.session_state.audio_data = None
    if 'selected_tone' not in st.session_state:
        st.session_state.selected_tone = "Neutral"
    if 'selected_voice' not in st.session_state:
        st.session_state.selected_voice = "alloy"
    
    # Sidebar for configuration
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # Tone selection
        st.subheader("Select Tone")
        tone = st.selectbox(
            "Choose the tone for your audiobook:",
            ["Neutral", "Suspenseful", "Inspiring"],
            index=["Neutral", "Suspenseful", "Inspiring"].index(st.session_state.selected_tone)
        )
        st.session_state.selected_tone = tone
        
        # Voice selection
        st.subheader("Select Voice")
        voice = st.selectbox(
            "Choose the voice for narration:",
            ["alloy", "echo", "fable", "onyx", "nova", "shimmer"],
            index=["alloy", "echo", "fable", "onyx", "nova", "shimmer"].index(st.session_state.selected_voice),
            help="Each voice has different characteristics. Alloy is balanced, Echo is calm, Fable is expressive."
        )
        st.session_state.selected_voice = voice
        
        # API Key status
        st.subheader("🔑 API Status")
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key:
            st.success("✅ OpenAI API Key detected")
        else:
            st.error("❌ OpenAI API Key not found")
            st.warning("Please set the OPENAI_API_KEY environment variable")
    
    # Main content area
    col1, col2 = st.columns(2)
    
    with col1:
        st.header("📝 Text Input")
        
        # Text input method selection
        input_method = st.radio(
            "Choose input method:",
            ["Paste Text", "Upload File"],
            horizontal=True
        )
        
        if input_method == "Paste Text":
            text_input = st.text_area(
                "Paste your text here:",
                height=300,
                placeholder="Enter the text you want to convert to an audiobook..."
            )
            if text_input and text_input != st.session_state.original_text:
                st.session_state.original_text = text_input
                st.session_state.rewritten_text = ""
                st.session_state.audio_data = None
        
        else:  # Upload File
            uploaded_file = st.file_uploader(
                "Upload a text file:",
                type=['txt'],
                help="Upload a .txt file containing the text you want to convert"
            )
            
            if uploaded_file is not None:
                try:
                    # Read the uploaded file
                    text_content = uploaded_file.read().decode('utf-8')
                    if text_content and text_content != st.session_state.original_text:
                        st.session_state.original_text = text_content
                        st.session_state.rewritten_text = ""
                        st.session_state.audio_data = None
                    
                    st.success(f"✅ File uploaded successfully! ({len(text_content)} characters)")
                    
                except Exception as e:
                    st.error(f"❌ Error reading file: {str(e)}")
        
        # Display original text
        if st.session_state.original_text:
            st.subheader("Original Text")
            st.text_area(
                "Original content:",
                value=st.session_state.original_text,
                height=200,
                disabled=True,
                key="original_display"
            )
            
            # Process button
            if st.button("🔄 Rewrite Text with Selected Tone", type="primary"):
                if not api_key:
                    st.error("❌ OpenAI API Key is required to process text")
                else:
                    with st.spinner(f"Rewriting text in {tone} tone..."):
                        try:
                            rewritten = text_processor.rewrite_text(
                                st.session_state.original_text, 
                                tone
                            )
                            st.session_state.rewritten_text = rewritten
                            st.session_state.audio_data = None  # Reset audio when text changes
                            st.success("✅ Text rewritten successfully!")
                            st.rerun()
                        except Exception as e:
                            st.error(f"❌ Error rewriting text: {str(e)}")
    
    with col2:
        st.header("🎭 Tone-Adapted Text")
        
        if st.session_state.rewritten_text:
            st.subheader(f"{tone} Version")
            st.text_area(
                "Rewritten content:",
                value=st.session_state.rewritten_text,
                height=200,
                disabled=True,
                key="rewritten_display"
            )
            
            # Generate audio button
            if st.button("🎙️ Generate Audio", type="primary"):
                if not api_key:
                    st.error("❌ OpenAI API Key is required to generate audio")
                else:
                    with st.spinner("Generating audio narration..."):
                        try:
                            audio_data = audio_processor.text_to_speech(
                                st.session_state.rewritten_text,
                                voice
                            )
                            st.session_state.audio_data = audio_data
                            st.success("✅ Audio generated successfully!")
                            st.rerun()
                        except Exception as e:
                            st.error(f"❌ Error generating audio: {str(e)}")
        
        elif st.session_state.original_text:
            st.info("👆 Click 'Rewrite Text' to see the tone-adapted version here")
        else:
            st.info("👈 Enter or upload text to get started")
    
    # Audio playback and download section
    if st.session_state.audio_data:
        st.header("🎧 Audio Output")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🔊 Play Audio")
            # Create audio player
            audio_bytes = io.BytesIO(st.session_state.audio_data)
            st.audio(audio_bytes, format='audio/mp3')
        
        with col2:
            st.subheader("💾 Download Audio")
            # Create download button
            audio_base64 = base64.b64encode(st.session_state.audio_data).decode()
            href = f'data:audio/mp3;base64,{audio_base64}'
            
            filename = f"echoverse_audiobook_{tone.lower()}_{voice}.mp3"
            
            st.download_button(
                label="📥 Download MP3",
                data=st.session_state.audio_data,
                file_name=filename,
                mime="audio/mp3",
                type="primary"
            )
            
            st.success(f"🎉 Your audiobook is ready!")
            st.info(f"**Tone:** {tone} | **Voice:** {voice}")
    
    # Footer
    st.markdown("---")
    st.markdown(
        """
        <div style='text-align: center; color: #666;'>
            <p>EchoVerse - Transforming text into expressive audio experiences</p>
            <p>Built with Streamlit & OpenAI</p>
        </div>
        """,
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()
