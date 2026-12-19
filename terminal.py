from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout,
    QPlainTextEdit, QLineEdit, QLabel, QHBoxLayout
)
class Terminal(QWidget):
    def __init__(self, command_handler, terminal_name):
        super().__init__()

        self.command_handler = command_handler
        self.name = terminal_name
        self.command_input = None
        self.output = None

        self.setWindowTitle(self.name)
        self.resize(900, 600)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)

        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.output.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.command_input = QLineEdit()
        prompt = QLabel("admin@server:~$")

        input_layout = QHBoxLayout()
        input_layout.addWidget(prompt)
        input_layout.addWidget(self.command_input, 1)

        layout.addWidget(self.output)
        layout.addLayout(input_layout)

        self.command_input.returnPressed.connect(self.handle_command)

        self.setStyleSheet("""
            QWidget {
                background-color: #101010;
                color: #00ff88;
                font-family: Consolas;
                font-size: 15px;
            }

            QPlainTextEdit, QLineEdit {
                border: none;
            }
        """)


    def handle_command(self):
        command = self.command_input.text().strip()
        self.command_input.clear()

        self.output.appendPlainText(f"admin@server:~$ {command}")

        response = self.command_handler.handle_command(command)
        self.output.appendPlainText(response)

    def interactive_command(self):
        command = self.command_input.text().strip()
        self.command_input.clear()