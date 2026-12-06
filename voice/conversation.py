
import time
from computer.command_router import CommandRouter
from voice.listener import VoiceListener
from voice.speaker import VoiceSpeaker
from core.llm import LLMEngine


def start_conversation():

    listener = VoiceListener()
    speaker = VoiceSpeaker()
    llm = LLMEngine("qwen2.5:3b")
    command_router = CommandRouter()

    print("\n==============================")
    print("       JARVIS ONLINE")
    print("==============================")

    speaker.speak("Hello sir. JARVIS is online. I am ready.")

    try:

        while True:

            start_time = time.perf_counter()

            user_input = listener.listen()

            listen_time = time.perf_counter() - start_time
            print(
                f"[PERFORMANCE] Listening: "
                f"{listen_time:.2f} seconds"
            )

            if not user_input:
                continue

            print("\nYou:", user_input)

            computer_response = command_router.handle(user_input)

            if computer_response is not None:

                print("\nJARVIS:", computer_response)

                start_time = time.perf_counter()

                speaker.speak(computer_response)

                speech_time = time.perf_counter() - start_time

                print(
                    f"[PERFORMANCE] Piper: "
                    f"{speech_time:.2f} seconds"
                )

                continue

            if user_input.lower().strip() in [
                "exit",
                "stop conversation",
                "goodbye"
            ]:

                speaker.speak("Goodbye sir. Shutting down.")
                break

            try:

                start_time = time.perf_counter()

                response = llm.generate_response(user_input)

                llm_time = time.perf_counter() - start_time

                print(
                    f"[PERFORMANCE] Ollama: "
                    f"{llm_time:.2f} seconds"
                )

                print("\nJARVIS:", response)

                start_time = time.perf_counter()

                speaker.speak(response)

                speech_time = time.perf_counter() - start_time

                print(
                    f"[PERFORMANCE] Piper: "
                    f"{speech_time:.2f} seconds"
                )

                print("JARVIS finished speaking.")

            except Exception as error:

                print("LLM Error:", error)

                speaker.speak(
                    "Sorry sir, something went wrong."
                )

    except KeyboardInterrupt:

        print("\nJARVIS shutting down.")

    finally:

        print("JARVIS offline.")


if __name__ == "__main__":
    start_conversation()
