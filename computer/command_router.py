
import os
import re

from computer.app_control import AppControl
from computer.file_manager import FileManager
from computer.file_search import FileSearch
from computer.intent_parser import IntentParser


class CommandRouter:

    def __init__(self):
        self.apps = AppControl()
        self.files = FileManager()
        self.searcher = FileSearch()
        self.parser = IntentParser("qwen2.5:3b")
        self.pending_close = None

    def handle(self, command):
        command = command.strip()

        if not command:
            return "Please say a command."

        if self.pending_close:
            answer = command.lower()

            if answer in ["yes", "yeah", "confirm", "do it"]:
                app = self.pending_close
                self.pending_close = None
                return self.apps.confirm_close(app, True)

            if answer in ["no", "nope", "cancel"]:
                app = self.pending_close
                self.pending_close = None
                return self.apps.confirm_close(app, False)

            return "Please say yes or no."

        intent = self.parser.parse(command)
        action = intent.get("action")
        target = intent.get("target", "").strip()

        if action == "chat":
            return None

        if action == "list_files":
            return self.files.show_files()

        if action == "open_app":
            return self.apps.open_app(target)

        if action == "close_app":
            result = self.apps.close_app(target.lower())

            if result.startswith("CONFIRMATION_REQUIRED:"):
                self.pending_close = target.lower()

            return result

        if action in ["navigate", "open_folder"]:
            if not target:
                return "Please specify a folder."

            parts = [p.strip() for p in re.split(r"[\\/]+", target) if p.strip()]

            for part in parts:
                result = self.files.go_to(part)

                if result.startswith(("Folder not found", "Cannot navigate", "Permission denied")):
                    return result

            if action == "open_folder":
                return self.files.open_current_folder()

            return result or "Navigation completed."

        if action == "open_file":
            return self.files.open_file(target)

        if action == "search_files":
            results = self.searcher.search(target)

            if results in ["No matching files found.", "Please provide a filename."]:
                return results

            paths = results.splitlines()

            if len(paths) == 1:
                try:
                    os.startfile(paths[0])
                    return f"Opening {os.path.basename(paths[0])}."
                except Exception as error:
                    return f"Could not open file: {error}"

            return f"I found {len(paths)} matching files. Please specify which one."

        return None


if __name__ == "__main__":
    router = CommandRouter()

    while True:
        command = input("You: ").strip()

        if command.lower() in ["exit", "quit"]:
            break

        response = router.handle(command)

        if response is not None:
            print("JARVIS:", response)
