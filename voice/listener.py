
import sounddevice as sd
import numpy as np
import queue
import threading
from faster_whisper import WhisperModel


class VoiceListener:

    def __init__(self):
        print("Loading Whisper...")

        self.model = WhisperModel(
            "base",
            device="cpu",
            compute_type="int8"
        )

        self.sample_rate = 16000
        self.audio_queue = queue.Queue(maxsize=50)
        self.running = False
        self.on_text = None

        print("Whisper ready!")

    def audio_callback(self, indata, frames, time, status):
        if status:
            print("Audio status:", status)

        try:
            self.audio_queue.put_nowait(indata.copy())
        except queue.Full:
            pass

    def listen(self, duration=None, on_text=None):
        print("Continuous listening started...")

        self.on_text = on_text
        self.running = True

        worker = threading.Thread(
            target=self.transcribe,
            daemon=True
        )
        worker.start()

        try:
            with sd.InputStream(
                samplerate=self.sample_rate,
                channels=1,
                dtype="float32",
                blocksize=4800,
                callback=self.audio_callback
            ):
                while self.running:
                    threading.Event().wait(0.1)

        except KeyboardInterrupt:
            print("Listening stopped.")

        except Exception as error:
            print("Microphone Error:", error)

        finally:
            self.running = False
            worker.join(timeout=2)

    def transcribe(self):
        while self.running:
            chunks = []

            try:
                chunks.append(self.audio_queue.get(timeout=1))

                for _ in range(9):
                    chunks.append(self.audio_queue.get(timeout=1))

            except queue.Empty:
                continue

            audio = np.concatenate(chunks).flatten()

            try:
                segments, _ = self.model.transcribe(
                    audio,
                    beam_size=1,
                    language="en",
                    vad_filter=True,
                    condition_on_previous_text=False
                )

                text = " ".join(
                    segment.text for segment in segments
                ).strip()

                if text:
                    print("You:", text)

                    if self.on_text:
                        self.on_text(text)

            except Exception as error:
                print("Transcription Error:", error)

    def stop(self):
        self.running = False


if __name__ == "__main__":
    listener = VoiceListener()
    listener.listen()
