import asyncio
import re
import edge_tts

VOICES = {
    'en': 'en-US-AriaNeural',
    'ml': 'ml-IN-SobhanaNeural',
}


class TTSError(Exception):
    """Raised when audio generation fails."""


async def _synthesize(text, voice):
    communicate = edge_tts.Communicate(text, voice)
    audio = b''
    async for chunk in communicate.stream():
        if chunk['type'] == 'audio':
            audio += chunk['data']
    return audio


def text_to_speech(text, language='en'):
    clean_text = re.sub(r'[*#_`]', '', text).strip()
    if not clean_text:
        raise TTSError('Nothing to speak.')

    voice = VOICES.get(language, VOICES['en'])

    try:
        audio = asyncio.run(asyncio.wait_for(_synthesize(clean_text, voice), timeout=30))
    except Exception as e:
        print('TTS error:', e)  
        raise TTSError('Could not generate the voice reply.') from e

    if not audio:
        raise TTSError('The voice service returned no audio.')

    return audio