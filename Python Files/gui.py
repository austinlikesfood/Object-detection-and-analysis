import sys
from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QLineEdit, QCheckBox, QTextEdit,
)
""" Basic start to Gui display with PySide6."""
class MyWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setStyleSheet("background-color: green;")
        self.setWindowTitle("My First App")
        self.resize(400, 300)

        # Layout arranges widgets; QVBoxLayout stacks them top to bottom
        layout = QVBoxLayout(self)

        # Label: shows text
        self.label = QLabel("Type your name below:")
        layout.addWidget(self.label)

        # Line edit: single-line text input
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Enter a name")
        layout.addWidget(self.name_input)

        # Checkbox: on/off option
        self.loud_box = QCheckBox("Shout it")
        layout.addWidget(self.loud_box)

        # Button: runs a function when clicked
        button = QPushButton("Greet")
        button.clicked.connect(self.greet)
        layout.addWidget(button)

        # Text edit: multi-line output area
        self.output = QTextEdit()
        self.output.setReadOnly(True)
        layout.addWidget(self.output)

    def greet(self):
        name = self.name_input.text() or "stranger"
        message = f"Hello, {name}!"
        if self.loud_box.isChecked():
            message = message.upper()
        self.output.append(message)

app = QApplication(sys.argv)
window = MyWindow()
window.show()
sys.exit(app.exec())