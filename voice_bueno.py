# voice.py
try:
    import speech_recognition as sr
except ImportError:
    sr = None


def escuchar_y_validar(keyword):
    if sr is None:
        print("speech_recognition no está instalado.")
        return False

    recognizer = sr.Recognizer()

    try:
        with sr.Microphone() as source:
            print("Escuchando...")
            recognizer.adjust_for_ambient_noise(source, duration=0.5)
            audio = recognizer.listen(source, timeout=4, phrase_time_limit=4)

        texto = recognizer.recognize_google(audio, language="es-ES").lower()
        print(f"Texto reconocido: {texto}")

        return keyword.lower() in texto

    except Exception as e:
        print(f"Error en reconocimiento de voz: {e}")
        return False