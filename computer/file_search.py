import os
from pathlib import Path


class FileSearch:

    def __init__(self):

        self.home = Path.home()

        self.search_folders = [
            self.home / "Desktop",
            self.home / "Documents",
            self.home / "Downloads",
            self.home / "Pictures",
            self.home / "Videos",
            self.home / "Music",
        ]

        # Include common OneDrive folders when available.
        onedrive = os.environ.get("OneDrive")

        if onedrive:
            onedrive = Path(onedrive)

            self.search_folders.extend([
                onedrive / "Desktop",
                onedrive / "Documents",
                onedrive / "Downloads",
                onedrive / "Pictures",
            ])

        # Keep only existing folders, without duplicates.
        self.search_folders = list(dict.fromkeys(
            folder for folder in self.search_folders
            if folder.is_dir()
        ))

    def search(self, filename):

        filename = filename.lower().strip()

        if not filename:
            return "Please provide a filename."

        results = []

        for folder in self.search_folders:

            for root, directories, files in os.walk(
                folder,
                followlinks=False
            ):

                # Skip hidden folders.
                directories[:] = [
                    name for name in directories
                    if not name.startswith(".")
                ]

                for name in files:

                    if filename in name.lower():

                        results.append(
                            str(Path(root) / name)
                        )

                        if len(results) >= 20:
                            return "\n".join(results)

        if not results:
            return "No matching files found."

        return "\n".join(results)


if __name__ == "__main__":

    searcher = FileSearch()

    print("JARVIS FILE SEARCH")
    print("------------------")

    query = input("Enter filename to search: ")

    results = searcher.search(query)

    print("\nSearch results:")
    print(results)