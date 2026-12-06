import wave
import winsound
from pathlib import Path
from piper import PiperVoice


class VoiceSpeaker:

    def __init__(self):
        base_dir = Path(__file__).resolve().parent

        model_path = base_dir / "models" / "en_US-lessac-medium.onnx"
        config_path = base_dir / "models" / "en_US-lessac-medium.onnx.json"

        self.output_path = base_dir / "speech.wav"

        if not model_path.exists():
            raise FileNotFoundError(f"Voice model not found: {model_path}")

        if not config_path.exists():
            raise FileNotFoundError(f"Voice config not found: {config_path}")

        print("[SPEAKER] Loading Piper voice...")

        self.voice = PiperVoice.load(
            str(model_path),
            config_path=str(config_path)
        )

        print("[SPEAKER] Voice ready!")

    def speak(self, text):

        if not text or not text.strip():
            return False

        try:
            print("[SPEAKER] Generating:", text)

            with wave.open(str(self.output_path), "wb") as wav_file:
                self.voice.synthesize_wav(text, wav_file)

            if not self.output_path.exists():
                raise FileNotFoundError("Speech file was not created.")

            print("[SPEAKER] Audio generated.")
            print("[SPEAKER] Playing audio...")

            winsound.PlaySound(
                str(self.output_path),
                winsound.SND_FILENAME
            )

            print("[SPEAKER] Playback completed.")
            return True

        except Exception as error:
            print("[SPEAKER ERROR]", repr(error))
            return False


if __name__ == "__main__":

    speaker = VoiceSpeaker()
    speaker.speak("Hello sir. JARVIS voice system is ready.")
