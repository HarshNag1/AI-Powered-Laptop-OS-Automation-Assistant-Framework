import sys
import os

def test_display():
    print("Testing display...")
    print(f"DISPLAY environment variable: {os.environ.get('DISPLAY', 'Not set')}")
    print(f"PYTHONPATH: {os.environ.get('PYTHONPATH', 'Not set')}")
    
    try:
        from PyQt6.QtWidgets import QApplication, QLabel
        print("PyQt6 imported successfully!")
        
        app = QApplication(sys.argv)
        print("QApplication created successfully!")
        
        label = QLabel("If you can see this, PyQt6 is working!")
        label.show()
        print("Window should be visible now.")
        
        print("Starting application event loop...")
        return app.exec()
    except Exception as e:
        print(f"Error: {str(e)}")
        return 1

if __name__ == "__main__":
    print("Starting test...")
    sys.exit(test_display())
