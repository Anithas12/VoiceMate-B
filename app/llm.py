import os
from google import genai
from google.genai import types


class LLMError(Exception):
    """Raised when the AI reply fails. The message is safe to show the user."""


def get_ai_reply(history, language='en'):
    api_key = os.getenv('GEMINI_API_KEY')
    model = os.getenv('GEMINI_MODEL', 'gemini-2.5-flash')

    if not api_key:
        raise LLMError('The AI service is not set up yet. Please contact the admin.')

    system_prompt = (
        "You are VoiceMate, a friendly voice assistant. "
        "Keep replies short and clear because they will be read aloud. "
        "Do not use markdown, bullet points or emojis."
    )
    if language == 'ml':
        system_prompt += " Always reply in Malayalam."

    contents = [
        types.Content(
            role='user' if m.role == 'user' else 'model',
            parts=[types.Part(text=m.text)],
        )
        for m in history
    ]

    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=model,
            contents=contents,
            config=types.GenerateContentConfig(system_instruction=system_prompt),
        )
        text = (response.text or '').strip()
    except Exception as e:
        print('LLM error:', e) 
        raise LLMError('Sorry, I could not get a reply right now. Please try again.') from e

    if not text:
        raise LLMError('The assistant returned an empty reply. Please try again.')

    return text