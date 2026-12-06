
import os
from pathlib import Path

class FileManager:
    def __init__(self):
        self.home = Path.home()
        self.onedrive = Path(os.environ.get("OneDrive", self.home / "OneDrive")).resolve()
        self.allowed_roots = [self.home.resolve(), self.onedrive]
        self.locations = {"home": self.home, "onedrive": self.onedrive}
        self.locations.update({n.lower(): self.find_folder(n) for n in ("Desktop", "Documents", "Downloads", "Pictures", "Videos", "Music")})
        self.current_folder = self.home.resolve()

    def find_folder(self, name):
        for folder in (self.home / name, self.onedrive / name):
            if folder.is_dir():
                return folder.resolve()
        return self.home / name

    def is_allowed(self, path):
        try:
            path = path.resolve()
            return any(path == root or root in path.parents for root in self.allowed_roots)
        except (OSError, RuntimeError):
            return False

    def find_child(self, folder, name):
        try:
            return next((p for p in folder.iterdir() if p.name.lower() == name.lower()), None)
        except PermissionError:
            return None

    def go_to(self, location):
        location = location.strip().strip('"').strip("'")
        if not location:
            return "Please specify a folder."

        if location.lower() == "back":
            target = self.current_folder.parent
            if not self.is_allowed(target):
                return "Cannot navigate outside approved folders."
        elif (known := self.locations.get(location.lower())) and known.is_dir() and self.is_allowed(known):
            target = known
        elif (requested := Path(location)).is_absolute():
            if requested.is_dir() and self.is_allowed(requested):
                target = requested
            else:
                return "Folder not found or outside approved folders."
        else:
            target = self.current_folder
            for part in location.replace("\\", "/").split("/"):
                part = part.strip()
                if not part or part == ".":
                    continue
                target = target.parent if part == ".." else self.find_child(target, part)
                if target is None:
                    return f"Folder not found: {part}"
                if not self.is_allowed(target):
                    return "Cannot navigate outside approved folders."

        if not target.is_dir():
            return "Folder not found."
        self.current_folder = target.resolve()
        return f"Now inside {self.current_folder}"

    def show_files(self):
        try:
            items = sorted(self.current_folder.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower()))
            return "\n".join(f"[{'FOLDER' if p.is_dir() else 'FILE'}] {p.name}" for p in items) if items else "This folder is empty."
        except PermissionError:
            return "Permission denied."

    def open_current_folder(self):
        if not self.is_allowed(self.current_folder):
            return "Access denied."
        try:
            os.startfile(str(self.current_folder))
            return "Opening folder."
        except Exception as e:
            return f"Error: {e}"

    def open_file(self, filename):
        path = self.find_child(self.current_folder, filename)
        if path is None or not path.is_file():
            return "File not found."
        if not self.is_allowed(path):
            return "Access denied."
        try:
            os.startfile(str(path))
            return f"Opening {path.name}."
        except Exception as e:
            return f"Error: {e}"


if __name__ == "__main__":
    manager = FileManager()
    print("JARVIS FILE MANAGER\n-------------------")
    print(manager.go_to("Documents"))
    print("\nFiles:")
    print(manager.show_files())
