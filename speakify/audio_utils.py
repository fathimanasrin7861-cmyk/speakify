import os
import io
from openai import OpenAI

class AudioProcessor:
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    
    def text_to_speech(self, text, voice="alloy"):
        """
        Convert text to speech using OpenAI's TTS API.
        
        Args:
            text (str): The text to convert to speech
            voice (str): The voice to use for narration
        
        Returns:
            bytes: Audio data in MP3 format
        """
        # Validate inputs
        if not text or not text.strip():
            raise ValueError("Text cannot be empty")
        
        # Available voices in OpenAI TTS
        available_voices = ["alloy", "echo", "fable", "onyx", "nova", "shimmer"]
        if voice not in available_voices:
            raise ValueError(f"Voice '{voice}' not supported. Available voices: {available_voices}")
        
        # Check text length (OpenAI TTS has a limit of 4096 characters)
        if len(text) > 4096:
            raise ValueError(f"Text is too long for TTS. Maximum 4096 characters allowed, got {len(text)}")
        
        try:
            # Generate speech using OpenAI TTS
            response = self.client.audio.speech.create(
                model="tts-1-hd",  # Use high-definition model for better quality
                voice=voice,
                input=text,
                response_format="mp3"
            )
            
            # Get the audio data
            audio_data = response.content
            
            if not audio_data:
                raise Exception("Empty audio response from OpenAI")
            
            return audio_data
            
        except Exception as e:
            raise Exception(f"Failed to generate speech: {str(e)}")
    
    def get_voice_info(self):
        """
        Get information about available voices.
        
        Returns:
            dict: Information about each available voice
        """
        return {
            "alloy": {
                "name": "Alloy",
                "description": "Balanced and neutral voice, suitable for most content"
            },
            "echo": {
                "name": "Echo", 
                "description": "Calm and soothing voice, good for relaxing content"
            },
            "fable": {
                "name": "Fable",
                "description": "Expressive and dynamic voice, great for storytelling"
            },
            "onyx": {
                "name": "Onyx",
                "description": "Deep and authoritative voice, suitable for serious content"
            },
            "nova": {
                "name": "Nova",
                "description": "Bright and energetic voice, good for inspiring content"
            },
            "shimmer": {
                "name": "Shimmer",
                "description": "Warm and friendly voice, suitable for conversational content"
            }
        }
    
    def validate_audio_length(self, text):
        """
        Estimate audio length and validate if it's reasonable.
        
        Args:
            text (str): Text to convert to speech
        
        Returns:
            dict: Estimated audio information
        """
        # Rough estimation: average reading speed is ~150 words per minute
        word_count = len(text.split())
        estimated_duration_minutes = word_count / 150
        estimated_duration_seconds = estimated_duration_minutes * 60
        
        # Warn if audio will be very long
        if estimated_duration_minutes > 30:
            raise ValueError(f"Text is very long and will result in ~{estimated_duration_minutes:.1f} minutes of audio. Consider splitting into smaller chunks.")
        
        return {
            "word_count": word_count,
            "estimated_duration_minutes": round(estimated_duration_minutes, 1),
            "estimated_duration_seconds": round(estimated_duration_seconds, 1)
        }
