from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QWidget, QVBoxLayout,
    QPlainTextEdit, QLineEdit, QLabel, QHBoxLayout,
    QGridLayout, QGroupBox, QSizePolicy)

class Terminal(QWidget):
    def __init__(self, command_handler, terminal_name):
        super().__init__()

        self.command_handler = command_handler
        self.name = terminal_name
        self.command_input = None
        self.output = None

        self.setWindowTitle(f"{self.name}")
        self.resize(900, 600)
        self.status_labels = []
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)

        info_box = QGroupBox("SERVER STATUS" if self.name == "SERVER" else "TESTER STATUS")
        info_box.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Fixed
        )

        self.set_status(QGridLayout(info_box))

        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.output.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.command_input = QLineEdit()
        prompt = QLabel(f"{self.name} >")

        input_layout = QHBoxLayout()
        input_layout.addWidget(prompt)
        input_layout.addWidget(self.command_input, 1)

        layout.addWidget(info_box)
        layout.addWidget(self.output,1)
        layout.addLayout(input_layout)

        self.command_input.returnPressed.connect(self.handle_command)

        self.setStyleSheet("""
            QWidget {
                background-color: #18181B;
                color: #FAFAFA;
                font-family: JetBrains Mono;
                font-size: 15px;
            }

            QPlainTextEdit, QLineEdit {
                border: none;
            }
        """)


    def handle_command(self):
        command = self.command_input.text().strip()
        self.command_input.clear()

        self.output.appendPlainText(f"{self.name} > {command}")

        response = self.command_handler.handle_command(command)
        if response:
            self.output.appendPlainText(response)
        self.refresh_status()


    def set_status(self, info_layout):
        info = self.command_handler.get_status()

        for i, value in enumerate(info):
            row = i // 3
            col = i % 3

            label = QLabel(value)
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.status_labels.append(label)
            info_layout.addWidget(label, row, col)

    def refresh_status(self):
        for label, value in zip(self.status_labels, self.command_handler.get_status()):
            label.setText(value)


    def write_output(self, text):
        self.output.appendPlainText(text)
        self.refresh_status()