import sys
from PySide6.QtWidgets import QApplication, QLabel

app = QApplication([])
screen = app.primaryScreen()
logical_size = screen.size()
label = QLabel("Hello, World!")
label.show()
app.exec()