import os
from openai import OpenAI

class TextProcessor:
    def __init__(self):
        self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    
    def rewrite_text(self, original_text, tone):
        """
        Rewrite the given text in the specified tone while preserving meaning.
        
        Args:
            original_text (str): The original text to rewrite
            tone (str): The desired tone (Neutral, Suspenseful, Inspiring)
        
        Returns:
            str: The rewritten text in the specified tone
        """
        # Define tone-specific prompts
        tone_prompts = {
            "Neutral": """
                Rewrite the following text in a clear, balanced, and neutral tone. 
                Maintain all the original information and meaning while making it 
                suitable for a professional audiobook narration. Use straightforward 
                language that is easy to understand and follow.
            """,
            "Suspenseful": """
                Rewrite the following text with a suspenseful and engaging tone. 
                Add dramatic tension, use compelling language, and create anticipation 
                while preserving all the original information and meaning. Make it 
                captivating for audiobook listeners who enjoy thrilling narratives.
            """,
            "Inspiring": """
                Rewrite the following text with an inspiring and motivational tone. 
                Use uplifting language, emphasize positive aspects, and create an 
                encouraging atmosphere while maintaining all the original information 
                and meaning. Make it perfect for listeners seeking motivation and empowerment.
            """
        }
        
        if tone not in tone_prompts:
            raise ValueError(f"Unsupported tone: {tone}")
        
        system_prompt = tone_prompts[tone]
        
        try:
            # the newest OpenAI model is "gpt-5" which was released August 7, 2025.
            # do not change this unless explicitly requested by the user
            response = self.client.chat.completions.create(
                model="gpt-5",
                messages=[
                    {
                        "role": "system", 
                        "content": system_prompt
                    },
                    {
                        "role": "user", 
                        "content": f"Text to rewrite:\n\n{original_text}"
                    }
                ],
                max_completion_tokens=4000
            )
            
            content = response.choices[0].message.content
            if not content:
                raise Exception("Empty response from OpenAI")
                
            rewritten_text = content.strip()
            
            if not rewritten_text:
                raise Exception("Empty response from OpenAI")
            
            return rewritten_text
            
        except Exception as e:
            raise Exception(f"Failed to rewrite text: {str(e)}")
    
    def validate_text_length(self, text, max_chars=4000):
        """
        Validate that the text is within acceptable length limits for processing.
        
        Args:
            text (str): Text to validate
            max_chars (int): Maximum allowed characters
        
        Returns:
            bool: True if valid, raises exception if not
        """
        if not text or not text.strip():
            raise ValueError("Text cannot be empty")
        
        if len(text) > max_chars:
            raise ValueError(f"Text is too long. Maximum {max_chars} characters allowed, got {len(text)}")
        
        return True
