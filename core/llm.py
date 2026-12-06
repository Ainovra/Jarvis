
import ollama
from core.memory import MemoryManager


class LLMEngine:

    def __init__(self, model_name):

        self.model_name = model_name
        self.memory = MemoryManager()

    def generate_response(self, prompt):

        lower_prompt = prompt.lower().strip()

        remember_phrases = [
            "remember that",
            "remember this",
            "don't forget that",
            "dont forget that"
        ]

        for phrase in remember_phrases:

            if lower_prompt.startswith(phrase):

                content = prompt[len(phrase):].strip(" :,.")
                
                if not content:
                    return "What would you like me to remember?"

                self.memory.save_memory(content)

                return "I've saved that in my memory."

        # Retrieve saved memories
        memories = self.memory.get_memories()

        memory_context = ""

        if memories:

            memory_context = "\n".join(
                f"- {item[1]}" for item in memories[-10:]
            )

        system_prompt = f"""
You are JARVIS, a helpful personal AI assistant.

Keep your answers concise and natural.
Use saved memories only when relevant.
Do not invent personal information.
If you do not know something, say so.

SAVED MEMORIES:
{memory_context}
"""

        response = ollama.chat(

            model=self.model_name,

            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],

            options={
                "num_predict": 120,
                "num_ctx": 2048,
                "temperature": 0.4
            },

            keep_alive="10m"
        )

        # Ollama internal performance timings
        load_time = response.get("load_duration", 0) / 1_000_000_000

        prompt_time = response.get("prompt_eval_duration", 0) / 1_000_000_000

        generation_time = response.get("eval_duration", 0) / 1_000_000_000

        print(f"[OLLAMA] Model loading: {load_time:.2f} seconds")
        print(f"[OLLAMA] Prompt processing: {prompt_time:.2f} seconds")
        print(f"[OLLAMA] Text generation: {generation_time:.2f} seconds")

        return response["message"]["content"]


if __name__ == "__main__":

    llm = LLMEngine("qwen2.5:3b")

    result = llm.generate_response("Explain Python in two sentences.")

    print("\nJARVIS:", result)
