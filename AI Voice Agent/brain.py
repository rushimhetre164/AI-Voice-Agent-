from groq import Groq

# Initialize Groq Client
# Replace with your actual API key
import os
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
def get_ai_response(user_query):
    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "system", 
                    "content": "You are a helpful, witty voice assistant. Keep answers concise (1-3 sentences) so they sound natural when spoken."
                },
                {"role": "user", "content": user_query}
            ],
        )
        return completion.choices[0].message.content
    except Exception as e:
        print(f"Groq Error: {e}")
        return "I'm having trouble connecting to my AI brain, but I can still help with system commands."