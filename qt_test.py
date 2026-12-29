import sys
import PyQt5.QtWidgets as qtw
import PyQt5.QtGui as qtg

class MainWindow(qtw.QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("My First Qt5 App")

        central = qtw.QWidget()
        layout = qtw.QVBoxLayout(central)
        self.setCentralWidget(central)

        # 1. Label
        self.my_label = qtw.QLabel("Hello, what is your name?")
        self.my_label.setFont(qtg.QFont('Helvetica', 18))
        layout.addWidget(self.my_label)

        # 2. Input Box (Name)
        self.my_input = qtw.QLineEdit()
        self.my_input.setPlaceholderText("Type Name Here")
        layout.addWidget(self.my_input)

        # 3. ComboBox (Gender)
        self.my_combo = qtw.QComboBox()
        self.my_combo.addItems(["Male", "Female", "Other"])
        layout.addWidget(self.my_combo)

        # 4. SpinBox (Age)
        self.my_spin = qtw.QSpinBox()
        self.my_spin.setRange(0, 120)  # Set valid age range
        self.my_spin.setValue(18)      # Set default value
        self.my_spin.setPrefix("Age: ") # Optional: adds text before the number
        layout.addWidget(self.my_spin)

        # 5. Button
        my_button = qtw.QPushButton("Tap me!")
        my_button.clicked.connect(self.press_it)
        layout.addWidget(my_button)

    def press_it(self):
        name = self.my_input.text()
        gender = self.my_combo.currentText()
        age = self.my_spin.value() # Get value from spinbox

        if not name:
            name = "Stranger"
            
        self.my_label.setText(f"Hello {name}, you are a {age} year old {gender}.")

if __name__ == '__main__':
    app = qtw.QApplication(sys.argv)
    mw = MainWindow()
    mw.show()
    sys.exit(app.exec_())
