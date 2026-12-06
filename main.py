
from PySide6.QtWidgets import QApplication
from interface.dashboard import JarvisDashboard


if __name__ == "__main__":
    app = QApplication([])
    window = JarvisDashboard()
    window.show()
    app.exec()
