import sys
from PySide6.QtWidgets import (
    QApplication, QWidget, QGridLayout, QVBoxLayout,
    QGroupBox, QLabel, QLineEdit, QCheckBox, QPushButton, QTextEdit,
)


class Dashboard(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Dashboard")
        self.setStyleSheet("background-color: #2e2e2e; color: #ffffff;")  # Dark theme

        # Grid with 2 rows and 2 columns
        grid = QGridLayout(self)
        grid.addWidget(self.make_greet_panel(), 0, 0)  # row 0, column 0 (top-left)
        grid.addWidget(self.make_counter_panel(), 0, 1)  # row 0, column 1 (top-right)
        grid.addWidget(self.make_notes_panel(), 1, 0)  # row 1, column 0 (bottom-left)
        grid.addWidget(self.make_log_panel(), 1, 1)  # row 1, column 1 (bottom-right)

        # Give each row and column equal share of the space when resized
        grid.setRowStretch(0, 1)
        grid.setRowStretch(1, 1)
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)

    """
    This is an example of how I want to make the dashboard.
    Each panel can have its own functionality.
    I would like to start with a dark theme and then make it more personal.
    """
    # ----- Panel 1: greeter -----
    def make_greet_panel(self):
        panel = QGroupBox("Greeter")
        layout = QVBoxLayout(panel)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Enter a name")
        layout.addWidget(self.name_input)

        self.loud_box = QCheckBox("Shout it")
        layout.addWidget(self.loud_box)

        button = QPushButton("Greet")
        button.clicked.connect(self.greet)
        layout.addWidget(button)

        self.output = QTextEdit()
        self.output.setReadOnly(True)
        layout.addWidget(self.output)

        return panel

    def greet(self):
        name = self.name_input.text() or "stranger"
        message = f"Hello, {name}!"
        if self.loud_box.isChecked():
            message = message.upper()
        self.output.append(message)
        self.log.append(f"Greeted {name}")

    # ----- Panel 2: counter -----
    def make_counter_panel(self):
        panel = QGroupBox("Counter")
        layout = QVBoxLayout(panel)

        self.count = 0
        self.count_label = QLabel("Count: 0")
        layout.addWidget(self.count_label)

        button = QPushButton("Add 1")
        button.clicked.connect(self.add_one)
        layout.addWidget(button)

        return panel

    def add_one(self):
        self.count += 1
        self.count_label.setText(f"Count: {self.count}")
        self.log.append(f"Count is now {self.count}")

    # ----- Panel 3: notes -----
    def make_notes_panel(self):
        panel = QGroupBox("Notes")
        layout = QVBoxLayout(panel)
        layout.addWidget(QTextEdit())
        return panel

    # ----- Panel 4: log -----
    def make_log_panel(self):
        panel = QGroupBox("Log")
        layout = QVBoxLayout(panel)

        self.log = QTextEdit()
        self.log.setReadOnly(True)
        layout.addWidget(self.log)

        return panel


app = QApplication.instance() or QApplication(sys.argv)

# Size the window to one quarter of the screen, as before
screen = app.primaryScreen().availableGeometry()
dashboard = Dashboard()
dashboard.resize(screen.width() // 2, screen.height() // 2)
dashboard.move(screen.x() + screen.width() // 4, screen.y() + screen.height() // 4)
dashboard.show()

sys.exit(app.exec())