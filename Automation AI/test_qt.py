import sys
from PyQt6.QtWidgets import QApplication, QLabel, QVBoxLayout, QWidget, QPushButton
from PyQt6.QtCore import Qt

def on_button_click():
    label.setText("Button clicked!")

app = QApplication(sys.argv)

# Create the main window
window = QWidget()
window.setWindowTitle("PyQt6 Test")
window.setGeometry(100, 100, 300, 200)

# Create a layout
layout = QVBoxLayout()

# Add a label
label = QLabel("PyQt6 is working!")
label.setAlignment(Qt.AlignmentFlag.AlignCenter)
layout.addWidget(label)

# Add a button
button = QPushButton("Click me!")
button.clicked.connect(on_button_click)
layout.addWidget(button)

# Set the layout on the window
window.setLayout(layout)

# Show the window
window.show()

# Run the application
sys.exit(app.exec())
