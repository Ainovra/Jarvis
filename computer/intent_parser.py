
import json
import ollama


class IntentParser:

    def __init__(self, model_name="qwen2.5:3b"):
        self.model_name = model_name

        self.allowed_actions = {
            "open_app",
            "close_app",
            "navigate",
            "open_folder",
            "open_file",
            "search_files",
            "list_files",
            "chat"
        }

    def parse(self, command):

        prompt = f"""
You are JARVIS intent parser.

Convert the user's request into JSON.

Allowed actions:
open_app, close_app, navigate, open_folder,
open_file, search_files, list_files, chat.

Rules:
- Identify the actual application or file name.
- Do not invent paths or application names.
- For folder navigation, preserve the folder path.
- For file search, preserve the search query.
- For normal questions, use chat.
- Never create or execute terminal commands.
- Never interpret a question as permission to delete or modify files.

Return ONLY JSON in this format:
{{"action": "open_app", "target": "Chrome"}}

User request:
{command}
"""

        try:

            response = ollama.chat(
                model=self.model_name,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                format="json",
                options={
                    "temperature": 0,
                    "num_predict": 100
                }
            )

            result = json.loads(
                response["message"]["content"]
            )

            action = result.get("action")
            target = result.get("target", "")

            if action not in self.allowed_actions:
                return {"action": "chat", "target": ""}

            if not isinstance(target, str):
                return {"action": "chat", "target": ""}

            return {
                "action": action,
                "target": target.strip()
            }

        except (ValueError, KeyError, TypeError):
            return {"action": "chat", "target": ""}

        except Exception as error:
            print("[INTENT PARSER ERROR]:", error)
            return {"action": "chat", "target": ""}
