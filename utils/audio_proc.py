import speech_recognition as sr
import io

def transcribe_audio(audio_bytes):
    """
    Transcribes audio bytes to text using Google Speech Recognition.
    """
    r = sr.Recognizer()
    try:
        # Convert audio bytes to an AudioFile-like object
        audio_file = io.BytesIO(audio_bytes)
        with sr.AudioFile(audio_file) as source:
            audio_data = r.record(source)
            text = r.recognize_google(audio_data)
            return text
    except sr.UnknownValueError:
        return "Could not understand audio"
    except sr.RequestError as e:
        return f"Could not request results; {e}"
    except Exception as e:
        return f"Speech recognition error: {e}"
