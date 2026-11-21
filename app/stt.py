import os
from google import genai
from google.genai import types


class STTError(Exception):
    """Speech-to-text failed because of a service problem."""


class NoSpeechError(STTError):
    """The recording had no clear speech."""


MIME_BY_EXT = {
    '.mp3': 'audio/mp3',
    '.wav': 'audio/wav',
    '.ogg': 'audio/ogg',
    '.webm': 'audio/webm',
    '.flac': 'audio/flac',
    '.aac': 'audio/aac',
}


def _guess_mime(filename, content_type):
    ext = os.path.splitext(filename or '')[1].lower()
    if ext in MIME_BY_EXT:
        return MIME_BY_EXT[ext]
    return (content_type or 'audio/wav').split(';')[0].strip()


def speech_to_text(audio_bytes, filename='', content_type='', language='en'):
    api_key = os.getenv('GEMINI_API_KEY')
    model = os.getenv('GEMINI_MODEL', 'gemini-2.5-flash')

    if not api_key:
        raise STTError('The speech service is not set up yet. Please contact the admin.')

    if language == 'ml':
        hint = ' The speaker is most likely speaking Malayalam; write it in Malayalam script.'
    else:
        hint = ' The speaker is most likely speaking English.'

    prompt = (
        'Transcribe the speech in this audio exactly as spoken. '
        'Return only the transcript, with no extra words, labels or quotes.'
        + hint +
        ' If there is no clear human speech, return exactly: NO_SPEECH'
    )

    try:
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=model,
            contents=[
                prompt,
                types.Part.from_bytes(
                    data=audio_bytes,
                    mime_type=_guess_mime(filename, content_type),
                ),
            ],
        )
        text = (response.text or '').strip()
    except Exception as e:
        print('STT error:', e)  
        raise STTError('Sorry, I could not understand the audio right now. Please try again.') from e

    if not text or 'NO_SPEECH' in text.upper():
        raise NoSpeechError("I couldn't hear any speech. Please try again and speak clearly.")

    return text

    