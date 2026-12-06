
import queue
from pathlib import Path

from PySide6.QtCore import QThread, Signal, Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import *

from voice.listener import VoiceListener
from voice.speaker import VoiceSpeaker
from computer.command_router import CommandRouter
from core.llm import LLMEngine


class JarvisWorker(QThread):
    status = Signal(str)
    transcript = Signal(str)
    response = Signal(str)

    def __init__(self):
        super().__init__()
        self.running = True
        self.commands = queue.Queue()

    def send_command(self, command):
        self.commands.put(command)

    def stop(self):
        self.running = False

def run(self):
    try:
        listener = VoiceListener()
        speaker = VoiceSpeaker()
        router = CommandRouter()
        llm = LLMEngine("qwen2.5:3b")

        speaker.speak("Hello sir. JARVIS is online.")

        while self.running:
            self.status.emit("Listening...")
            command = listener.listen(duration=3)

            if not self.running:
                break

            if not command:
                continue

            self.transcript.emit(command)

            if command.lower().strip() in ("exit", "goodbye"):
                break

            self.status.emit("Thinking...")

            answer = router.handle(command)

            if answer is None:
                answer = llm.generate_response(command)

            self.response.emit(str(answer))
            speaker.speak(str(answer))

        self.status.emit("JARVIS OFFLINE")

    except Exception as e:
        self.response.emit(f"Error: {e}")
        self.status.emit("System error")


class JarvisDashboard(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("JARVIS AI")
        self.resize(1200, 750)
        self.setMinimumSize(800, 550)

        # Background
        self.background = QLabel(self)
        path = Path(__file__).resolve().parent.parent / "assests" / "dashboard.png"
        self.pixmap = QPixmap(str(path))

        if self.pixmap.isNull():
            print("Background image not found:", path)

        # Labels
        self.status_label = QLabel("JARVIS STARTING...")
        self.transcript_label = QLabel("You:")
        self.response_label = QLabel("JARVIS: Initializing...")
        self.response_label.setWordWrap(True)

        self.status_label.setStyleSheet(
            "color:#65d9ff;background:rgba(5,15,30,190);"
            "padding:12px;font-size:17px;font-weight:bold;border-radius:8px"
        )

        for label in (self.transcript_label, self.response_label):
            label.setStyleSheet(
                "color:white;background:rgba(5,15,30,190);"
                "padding:10px;border-radius:8px;font-size:14px"
            )

        # Input and buttons
        self.input_box = QLineEdit()
        self.input_box.setPlaceholderText("Type a command...")
        self.input_box.setStyleSheet(
            "color:white;background:rgba(10,25,45,230);"
            "padding:12px;border:1px solid #35bfff;border-radius:8px"
        )
        self.input_box.returnPressed.connect(self.send_text)

        self.send_button = QPushButton("SEND")
        self.mic_button = QPushButton("MIC ACTIVE")
        self.stop_button = QPushButton("EXIT")

        style = (
            "QPushButton{color:white;background:#123b60;padding:12px;"
            "border:1px solid #35bfff;border-radius:8px;font-weight:bold}"
            "QPushButton:hover{background:#17649a}"
        )

        for button in (self.send_button, self.mic_button, self.stop_button):
            button.setStyleSheet(style)

        self.send_button.clicked.connect(self.send_text)
        self.mic_button.clicked.connect(self.toggle_mic)
        self.stop_button.clicked.connect(self.close)

        # Layout
        layout = QVBoxLayout()
        layout.setContentsMargins(25, 20, 25, 20)
        layout.addWidget(self.status_label)
        layout.addStretch()
        layout.addWidget(self.transcript_label)
        layout.addWidget(self.response_label)

        controls = QHBoxLayout()
        controls.addWidget(self.input_box, 1)
        controls.addWidget(self.send_button)
        controls.addWidget(self.mic_button)
        controls.addWidget(self.stop_button)
        layout.addLayout(controls)

        self.container = QWidget(self)
        self.container.setLayout(layout)
        self.container.setStyleSheet("background:transparent")

        # Worker connections
        self.worker = JarvisWorker()
        self.worker.status.connect(self.status_label.setText)
        self.worker.transcript.connect(
            lambda t: self.transcript_label.setText("You: " + t)
        )
        self.worker.response.connect(self.response_label.setText)
        self.worker.start()

    def resizeEvent(self, event):
        self.background.setGeometry(self.rect())

        if not self.pixmap.isNull():
            self.background.setPixmap(self.pixmap.scaled(
                self.size(),
                Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                Qt.TransformationMode.SmoothTransformation
            ))

        self.background.lower()
        self.container.setGeometry(self.rect())
        self.container.raise_()
        super().resizeEvent(event)

    def send_text(self):
        command = self.input_box.text().strip()
        if command:
            self.worker.send_command(command)
            self.input_box.clear()

    def toggle_mic(self):
        if self.worker.running:
            self.worker.stop()
            self.mic_button.setText("MIC STOPPED")
            self.status_label.setText("Microphone stopped.")

    def closeEvent(self, event):
        self.worker.stop()
        if self.worker.isRunning():
            self.worker.wait(5000)
        event.accept()


if __name__ == "__main__":
    app = QApplication([])
    window = JarvisDashboard()
    window.show()
    app.exec()
