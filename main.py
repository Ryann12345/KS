import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QFont
from config import FONTS
from ui.main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    
    app.setStyle('Fusion')
    
    font = QFont(FONTS["family"], FONTS["size_normal"])
    app.setFont(font)
    
    app.setStyleSheet(f"""
        QToolTip {{
            background-color: #333333;
            color: white;
            border: 1px solid #555555;
            border-radius: 4px;
            padding: 4px 8px;
        }}
    """)
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
