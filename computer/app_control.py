
import os, re, json, shutil, subprocess, winreg
from pathlib import Path

class AppControl:
    def __init__(self):
        self.apps_cache = None

    def normalize(self, name):
        return re.sub(r"[^a-z0-9]", "", name.lower())

    def discover_apps(self):
        if self.apps_cache is not None:
            return self.apps_cache
        apps = []
        try:
            result = subprocess.run(
                ["powershell.exe", "-NoProfile", "-Command",
                 "Get-StartApps | Select-Object Name,AppID | ConvertTo-Json -Compress"],
                capture_output=True, text=True, timeout=15)
            if result.returncode == 0 and result.stdout.strip():
                data = json.loads(result.stdout)
                for item in data if isinstance(data, list) else [data]:
                    if item.get("Name") and item.get("AppID"):
                        apps.append({"name": item["Name"], "type": "app_id", "path": item["AppID"]})
        except Exception as e:
            print("[APP DISCOVERY]", e)

        folders = [
            Path(os.environ.get("APPDATA", "")) / "Microsoft/Windows/Start Menu/Programs",
            Path(os.environ.get("PROGRAMDATA", "")) / "Microsoft/Windows/Start Menu/Programs",
            Path.home() / "Desktop",
            Path(os.environ.get("PUBLIC", "C:/Users/Public")) / "Desktop"
        ]
        for folder in folders:
            if folder.is_dir():
                for root, _, files in os.walk(folder):
                    for file in files:
                        if file.lower().endswith(".lnk"):
                            path = Path(root) / file
                            apps.append({"name": path.stem, "type": "shortcut", "path": str(path)})
        self.apps_cache = apps
        return apps

    def find_app(self, query):
        query = self.normalize(query)
        if not query:
            return None, "Please specify an application."

        apps = self.discover_apps()
        matches = [a for a in apps if self.normalize(a["name"]) == query]
        if not matches:
            matches = [a for a in apps if query in self.normalize(a["name"])]
        matches = list({(a["name"], a["type"], a["path"]): a for a in matches}.values())

        if len(matches) == 1:
            return matches[0], None
        if len(matches) > 1:
            names = sorted({a["name"] for a in matches})
            return None, "Multiple applications found: " + ", ".join(names[:8]) + ". Please specify the application."

        executable = shutil.which(query) or shutil.which(query + ".exe")
        if executable:
            return {"name": query, "type": "executable", "path": executable}, None

        locations = [
            (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\App Paths"),
            (winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\App Paths")
        ]
        for hive, location in locations:
            try:
                with winreg.OpenKey(hive, location) as key:
                    for i in range(winreg.QueryInfoKey(key)[0]):
                        name = winreg.EnumKey(key, i)
                        if self.normalize(name) == query:
                            with winreg.OpenKey(key, name) as subkey:
                                path, _ = winreg.QueryValueEx(subkey, "")
                            if Path(path).is_file():
                                return {"name": name, "type": "executable", "path": path}, None
            except OSError:
                continue
        return None, f"Application not found: {query}"

    def open_app(self, app_name):
        app, error = self.find_app(app_name)
        if error:
            return error
        try:
            if app["type"] == "app_id":
                subprocess.Popen(["explorer.exe", "shell:AppsFolder\\" + app["path"]])
            else:
                os.startfile(app["path"])
            return f"Opening {app['name']}."
        except Exception as e:
            return f"Could not open application: {e}"


if __name__ == "__main__":
    launcher = AppControl()
    while True:
        name = input("\nApplication to open (exit to quit): ")
        if name.lower() == "exit":
            break
        print(launcher.open_app(name))
