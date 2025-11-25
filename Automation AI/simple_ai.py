import sys
import os
import json
import subprocess
import speech_recognition as sr
import pyttsx3
import psutil
import pyautogui
import webbrowser
import platform
import time
import requests
import socket
import ctypes
import pyjokes
import importlib.util
import inspect
from pathlib import Path
from typing import Dict, Any, List, Optional, Type
from datetime import datetime

# PyQt6 imports
from PyQt6.QtCore import Qt, QSize, QTimer, QPropertyAnimation, QEasingCurve, QPoint, QRectF, QUrl, QEvent
from PyQt6.QtGui import (
    QIcon, QColor, QPainter, QLinearGradient, QPen, QBrush, QPixmap, 
    QFont, QKeySequence, QAction, QPainterPath, QFontMetrics, QShortcut
)
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QVBoxLayout, QHBoxLayout, QWidget, QLabel,
    QPushButton, QTextEdit, QSystemTrayIcon, QMenu, QSpacerItem,
    QSizePolicy, QFrame, QStyle, QStyleFactory, QInputDialog, QLineEdit,
    QGraphicsDropShadowEffect
)
from PyQt6.QtSvgWidgets import QSvgWidget
from PyQt6.QtMultimedia import QMediaPlayer, QAudioOutput

# Local imports
from utils import ConfigManager, get_system_info, open_application
from plugins import BasePlugin, load_plugins

class AnimatedButton(QPushButton):
    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                          stop:0 #6a11cb, stop:1 #2575fc);
                color: white;
                border: none;
                padding: 12px 24px;
                border-radius: 25px;
                font-size: 14px;
                font-weight: bold;
                text-transform: uppercase;
                letter-spacing: 1px;
                box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                          stop:0 #6a11cb, stop:1 #4a6cf7);
            }
            QPushButton:pressed {
                padding: 11px 23px;
                margin: 1px;
            }
        """)

class VoiceAssistantUI(QMainWindow):
    def __init__(self):
        super().__init__()
        
        # Initialize configuration
        self.config = ConfigManager()
        
        # Initialize UI
        self.initUI()
        self.initVoiceEngine()
        self.setupSystemTray()
        self.setupShortcuts()
        
        # Load plugins
        self.plugins = {}
        self.load_plugins()
        
        # Show welcome message
        self.show_welcome_message()
        
    def initUI(self):
        # Set window properties
        self.setWindowTitle(self.config.get('app_name', 'NOVA AI Assistant'))
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setMinimumSize(400, 600)
        
        # Apply theme
        self.apply_theme()
        
        # Main widget and layout
        main_widget = QWidget()
        main_widget.setObjectName("mainWidget")
        self.setCentralWidget(main_widget)
        
        layout = QVBoxLayout(main_widget)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Header with drag functionality
        self.header = QWidget()
        self.header.setFixedHeight(40)
        self.header.mousePressEvent = self.mousePressEvent
        self.header.mouseMoveEvent = self.mouseMoveEvent
        
        header_layout = QHBoxLayout(self.header)
        header_layout.setContentsMargins(0, 0, 10, 0)
        
        self.title = QLabel("NOVA AI")
        self.title.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 20px;
                font-weight: bold;
                padding: 5px 0;
            }
        """)
        
        self.close_btn = QPushButton("×")
        self.close_btn.setFixedSize(30, 30)
        self.close_btn.clicked.connect(self.hide)
        self.close_btn.setStyleSheet("""
            QPushButton {
                background: transparent;
                color: white;
                font-size: 20px;
                border: none;
                border-radius: 15px;
            }
            QPushButton:hover {
                background: rgba(255, 255, 255, 0.1);
            }
        """)
        
        header_layout.addWidget(self.title)
        header_layout.addStretch()
        header_layout.addWidget(self.close_btn)
        
        # Voice visualization
        self.voice_visualization = QWidget()
        self.voice_visualization.setFixedHeight(120)
        self.voice_visualization.setObjectName("voiceViz")
        self.voice_visualization.setStyleSheet("""
            #voiceViz {
                background: rgba(255, 255, 255, 0.03);
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 15px;
            }
        """)
        
        # Add visualization layout
        viz_layout = QHBoxLayout(self.voice_visualization)
        viz_layout.setContentsMargins(20, 20, 20, 20)
        
        # Add visualization bars
        self.viz_bars = []
        for _ in range(10):
            bar = QWidget()
            bar.setFixedWidth(10)
            bar.setStyleSheet("""
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 #6a11cb, stop:1 #2575fc
                );
                border-radius: 5px;
            """)
            self.viz_bars.append(bar)
            viz_layout.addWidget(bar)
        
        # Add spacer to center the bars
        viz_layout.addStretch()
        
        # Response area
        self.response_area = QTextEdit()
        self.response_area.setReadOnly(True)
        self.response_area.setStyleSheet("""
            QTextEdit {
                background: rgba(255, 255, 255, 0.05);
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 15px;
                color: white;
                padding: 15px;
                font-size: 14px;
                min-height: 120px;
            }
        """)
        
        # Text input area
        self.input_area = QTextEdit()
        self.input_area.setPlaceholderText("Type your command here and press Enter to send (Shift+Enter for new line)...")
        self.input_area.setMaximumHeight(80)
        self.input_area.setStyleSheet("""
            QTextEdit {
                background: rgba(255, 255, 255, 0.07);
                border: 1px solid rgba(255, 255, 255, 0.15);
                border-radius: 15px;
                color: white;
                padding: 10px;
                font-size: 14px;
                selection-background-color: #6a11cb;
            }
            QTextEdit:focus {
                border: 1px solid #6a11cb;
            }
        """)
        self.input_area.installEventFilter(self)
        
        # Buttons layout
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        
        # Text input submit button
        self.text_submit_btn = AnimatedButton("📝 Send")
        self.text_submit_btn.clicked.connect(self.process_text_input)
        self.text_submit_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #2b5876, stop:1 #4e4376);
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 15px;
                font-weight: bold;
                min-width: 100px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #3b6886, stop:1 #5e5386);
            }
            QPushButton:pressed {
                padding: 9px 19px;
                margin: 1px;
            }
        """)
        
        # Voice command button
        self.voice_btn = AnimatedButton("🎤 Voice")
        self.voice_btn.clicked.connect(self.toggle_voice_recognition)
        self.voice_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #6a11cb, stop:1 #2575fc);
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 15px;
                font-weight: bold;
                min-width: 100px;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #7a1bdb, stop:1 #3585ff);
            }
            QPushButton:pressed {
                padding: 9px 19px;
                margin: 1px;
            }
        """)
        
        # Add buttons to layout
        button_layout.addWidget(self.text_submit_btn)
        button_layout.addWidget(self.voice_btn)
        
        # Add widgets to layout
        layout.addWidget(self.header)
        layout.addWidget(self.voice_visualization)
        layout.addWidget(self.response_area)
        layout.addWidget(self.input_area)
        layout.addLayout(button_layout)
        
        # Add some quick action buttons
        quick_actions = QHBoxLayout()
        
        actions = [
            ("🌐 Browser", self.open_browser),
            ("📂 Explorer", self.open_explorer),
            ("📷 Screenshot", self.take_screenshot),
            ("🔊 Volume", self.adjust_volume)
        ]
        
        for text, callback in actions:
            btn = QPushButton(text)
            btn.setStyleSheet("""
                QPushButton {
                    background: rgba(255, 255, 255, 0.1);
                    color: white;
                    border: none;
                    border-radius: 15px;
                    padding: 8px 12px;
                    margin: 0 5px;
                }
                QPushButton:hover {
                    background: rgba(255, 255, 255, 0.2);
                }
            """)
            btn.clicked.connect(callback)
            quick_actions.addWidget(btn)
        
        layout.addLayout(quick_actions)
        
        # System info
        self.system_info = QLabel()
        self.system_info.setStyleSheet("color: rgba(255, 255, 255, 0.6); font-size: 12px;")
        self.update_system_info()
        layout.addWidget(self.system_info)
        
        # Update system info every 5 seconds
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_system_info)
        self.timer.start(5000)
        
        # Voice recognition
        self.recognizer = sr.Recognizer()
        self.is_listening = False
        
        # Set window style
        self.setStyleSheet("""
            #mainWidget {
                background: qlineargradient(
                    x1: 0, y1: 0, x2: 1, y2: 1,
                    stop: 0 #0f0c29, stop: 0.5 #302b63, stop: 1 #24243e
                );
                border-radius: 20px;
            }
        """)
        
        # Show window in bottom right corner
        self.adjustSize()
        screen = QApplication.primaryScreen().geometry()
        self.move(screen.width() - self.width() - 20, 
                 screen.height() - self.height() - 60)
    
    def initVoiceEngine(self):
        try:
            self.engine = pyttsx3.init()
            voices = self.engine.getProperty('voices')
            
            # Get voice settings from config
            voice_speed = self.config.get('settings.voice_speed', 175)
            voice_volume = self.config.get('settings.voice_volume', 0.9)
            
            # Set voice properties
            self.engine.setProperty('rate', voice_speed)
            self.engine.setProperty('volume', voice_volume)
            
            # Try to find a natural-sounding voice
            preferred_voices = ['zira', 'david', 'hazel', 'eva']
            
            for voice in voices:
                if any(v in voice.name.lower() for v in preferred_voices):
                    self.engine.setProperty('voice', voice.id)
                    break
            
        except Exception as e:
            print(f"Error initializing voice engine: {e}")
            # Fallback to default voice
            try:
                self.engine = pyttsx3.init()
            except:
                self.engine = None
                print("Could not initialize text-to-speech engine")
    
    def setupSystemTray(self):
        self.tray_icon = QSystemTrayIcon(self)
        self.tray_icon.setIcon(self.style().standardIcon(
            getattr(QStyle.StandardPixmap, 'SP_ComputerIcon')))
        
        show_action = QAction("Show", self)
        quit_action = QAction("Exit", self)
        show_action.triggered.connect(self.show)
        quit_action.triggered.connect(QApplication.quit)
        
        tray_menu = QMenu()
        tray_menu.addAction(show_action)
        tray_menu.addAction(quit_action)
        
        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.show()
        
        self.tray_icon.activated.connect(self.tray_icon_activated)
    
    def tray_icon_activated(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self.show() if self.isHidden() else self.hide()
    
    def toggle_voice_recognition(self):
        if not self.is_listening:
            self.start_voice_recognition()
        else:
            self.stop_voice_recognition()
    
    def start_voice_recognition(self):
        self.is_listening = True
        self.voice_btn.setText("🎤 Listening...")
        self.voice_btn.setStyleSheet("""
            QPushButton {
                background: #ff4d4d;
                color: white;
                border: none;
                padding: 12px 24px;
                border-radius: 25px;
                font-size: 14px;
                font-weight: bold;
            }
        """)
        
        # Start listening in a separate thread to avoid freezing the UI
        self.recognizer_thread = threading.Thread(target=self.listen_for_speech)
        self.recognizer_thread.daemon = True
        self.recognizer_thread.start()
    
    def stop_voice_recognition(self):
        self.is_listening = False
        self.voice_btn.setText("🎤 Voice Command")
        self.voice_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                                          stop:0 #6a11cb, stop:1 #2575fc);
                color: white;
                border: none;
                padding: 12px 24px;
                border-radius: 25px;
                font-size: 14px;
                font-weight: bold;
            }
        """)
    
    def listen_for_speech(self):
        with sr.Microphone() as source:
            self.recognizer.adjust_for_ambient_noise(source)
            try:
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=5)
                text = self.recognizer.recognize_google(audio)
                self.process_voice_command(text)
            except sr.UnknownValueError:
                self.show_response("Sorry, I didn't catch that. Could you repeat?")
            except sr.RequestError as e:
                self.show_response(f"Could not request results; {e}")
            except Exception as e:
                self.show_response(f"Error: {str(e)}")
            finally:
                self.stop_voice_recognition()
    
    def process_voice_command(self, command):
        command = command.lower()
        response = "I'm not sure how to help with that."
        
        # Greeting
        if any(word in command for word in ["hello", "hi", "hey"]):
            response = "Hello! I'm NOVA, your AI assistant. How can I help you today?"
            
        # System commands
        elif "open browser" in command:
            self.open_browser()
            response = "Opening your default web browser."
            
        elif "open file explorer" in command or "open explorer" in command:
            self.open_explorer()
            response = "Opening File Explorer."
            
        elif "take a screenshot" in command or "capture screen" in command:
            self.take_screenshot()
            response = "Screenshot taken and saved to your desktop."
            
        elif "volume" in command or "sound" in command:
            self.adjust_volume()
            response = "Opening volume controls."
            
        # System information
        elif "what time is it" in command or "current time" in command:
            current_time = datetime.now().strftime("%I:%M %p")
            response = f"The current time is {current_time}."
            
        elif "what day is it" in command or "what's the date" in command:
            current_date = datetime.now().strftime("%A, %B %d, %Y")
            response = f"Today is {current_date}."
            
        elif "system status" in command or "system info" in command:
            cpu_percent = psutil.cpu_percent()
            memory = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            response = (
                f"System Status:\n"
                f"CPU Usage: {cpu_percent}%\n"
                f"Memory Usage: {memory.percent}%\n"
                f"Disk Usage: {disk.percent}%"
            )
            
        # Web search
        elif command.startswith("search for ") or command.startswith("search "):
            query = command.replace("search for ", "").replace("search ", "")
            self.search_web(query)
            response = f"Searching the web for {query}."
            
        # Open applications
        elif command.startswith("open "):
            app_name = command[5:].strip()
            if self.open_application(app_name):
                response = f"Opening {app_name}."
            else:
                response = f"I couldn't find {app_name} on your system."
                
        # Tell a joke
        elif "tell me a joke" in command or "say something funny" in command:
            response = pyjokes.get_joke()
            
        # Exit command
        elif "exit" in command or "close" in command or "goodbye" in command:
            self.close()
            return
        
        self.show_response(f"You said: {command}\n\n{response}")
        self.speak(response)
    
    def speak(self, text):
        self.engine.say(text)
        self.engine.runAndWait()
    
    def process_text_input(self):
        """Process text input from the text area."""
        text = self.input_area.toPlainText().strip()
        if text:
            # Add user message to response area
            self.append_to_response(f"You: {text}")
            self.input_area.clear()
            
            # Process the command
            self.process_command(text)
    
    def append_to_response(self, text):
        """Append text to the response area."""
        cursor = self.response_area.textCursor()
        cursor.movePosition(cursor.End)
        if self.response_area.toPlainText():
            cursor.insertText("\n\n")
        cursor.insertText(text)
        self.response_area.ensureCursorVisible()
    
    def show_response(self, text):
        """Display the assistant's response."""
        self.append_to_response(f"NOVA: {text}")
    
    def process_command(self, command):
        """Process a command from either voice or text input."""
        # First try to handle with plugins
        for plugin in self.plugins.values():
            if plugin.enabled and hasattr(plugin, 'handle_command'):
                response = plugin.handle_command('text_command', [command])
                if response:
                    self.show_response(response)
                    return
        
        # Then try built-in commands
        self.process_voice_command(command)
    
    def open_browser(self, url=None):
        """Open a URL in the default or configured browser."""
        if not url:
            url = "https://www.google.com"
            
        browser = self.config.get('applications.browser', 'default')
        
        try:
            if browser == 'default' or not browser:
                webbrowser.open(url)
            else:
                # Try to open with the specified browser
                if platform.system() == 'Windows':
                    os.startfile(url)
                elif platform.system() == 'Darwin':
                    subprocess.Popen(['open', '-a', browser, url])
                else:  # Linux
                    subprocess.Popen(['xdg-open', url])
            return True
        except Exception as e:
            print(f"Error opening browser: {e}")
            # Fallback to default browser
            webbrowser.open(url)
            return False
        
    def search_web(self, query: str) -> bool:
        """Search the web for the given query."""
        try:
            search_url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
            return self.open_browser(search_url)
        except Exception as e:
            print(f"Error performing web search: {e}")
            return False
        
    def open_application(self, app_name: str) -> bool:
        """Try to open an application by name using the utility function."""
        from utils import open_application as open_app
        return open_app(app_name)
    
    def open_explorer(self):
        if platform.system() == "Windows":
            os.startfile("explorer.exe")
        elif platform.system() == "Darwin":
            subprocess.Popen(["open", "/System/Applications/Utilities/Terminal.app"])
        else:
            subprocess.Popen(["xdg-open", os.path.expanduser("~")])
    
    def take_screenshot(self):
        try:
            desktop = os.path.join(os.path.join(os.environ['USERPROFILE']), 'Desktop')
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = os.path.join(desktop, f"screenshot_{timestamp}.png")
            screenshot = pyautogui.screenshot()
            screenshot.save(filename)
            self.show_response(f"Screenshot saved as {filename}")
        except Exception as e:
            self.show_response(f"Failed to take screenshot: {str(e)}")
    
    def adjust_volume(self):
        # This is a placeholder. In a real app, you'd interface with system volume controls
        self.show_response("Adjusting system volume...")
    
    def update_system_info(self):
        """Update the system information display."""
        try:
            sys_info = get_system_info()
            
            # Network status
            net_status = "🌐" if sys_info.get('network_status', False) else "❌"
            
            # Battery status
            battery = sys_info.get('battery', {})
            battery_status = ""
            if battery and battery.get('percent') is not None:
                battery_icon = "🔋" if battery.get('power_plugged', False) else "🔌"
                battery_status = f" | {battery_icon} {battery['percent']:.0f}%"
            
            # Format the status text
            info_parts = [
                f"{net_status}",
                f"CPU: {sys_info.get('cpu_percent', 0):.0f}%",
                f"RAM: {sys_info.get('memory_percent', 0):.0f}%",
                f"💾 {sys_info.get('disk_percent', 0):.0f}%",
                f"🕒 {datetime.now().strftime('%H:%M')}",
                battery_status
            ]
            
            # Remove empty parts and join with separators
            info = " | ".join(filter(None, info_parts))
            self.system_info.setText(info)
            
            # Update voice visualization based on system load
            self.update_voice_visualization(sys_info.get('cpu_percent', 0))
            
        except Exception as e:
            print(f"Error updating system info: {e}")
            self.system_info.setText("System monitoring unavailable")
            
    def update_voice_visualization(self, level):
        # This is a placeholder for actual voice visualization
        # In a real implementation, this would respond to microphone input
        pass
    
    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_start = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()
    
    def eventFilter(self, obj, event):
        if obj is self and event.type() == QEvent.WindowStateChange:
            if self.windowState() & Qt.WindowMinimized:
                self.hide()
                return True
        # Handle Enter key in input area
        elif obj is self.input_area and event.type() == QEvent.KeyPress:
            if event.key() == Qt.Key_Return and not (event.modifiers() & Qt.ShiftModifier):
                self.process_text_input()
                return True
        return super().eventFilter(obj, event)
    
    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.MouseButton.LeftButton:
            self.move(event.globalPosition().toPoint() - self.drag_start)
            event.accept()
    
    def closeEvent(self, event):
        event.ignore()
        self.hide()
        self.tray_icon.showMessage(
            "NOVA AI Assistant",
            "The application is still running in the system tray.",
            QSystemTrayIcon.MessageIcon.Information,
            2000
        )

    # Plugin management
    def load_plugins(self):
        """Load all available plugins."""
        try:
            # Get the plugins directory
            plugins_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'plugins')
            
            # Load plugins
            self.plugins = load_plugins(plugins_dir, self)
            
            # Activate all loaded plugins
            for plugin in self.plugins.values():
                try:
                    plugin.activate()
                    print(f"Activated plugin: {plugin.name} v{plugin.version}")
                except Exception as e:
                    print(f"Error activating plugin {plugin.name}: {e}")
                    
        except Exception as e:
            print(f"Error loading plugins: {e}")
    
    def setupShortcuts(self):
        """Set up global shortcuts."""
        # Show/hide window
        show_hide = QShortcut(
            QKeySequence(self.config.get('settings.hotkey_show', 'Ctrl+Alt+N')), 
            self
        )
        show_hide.activated.connect(self.toggle_window_visibility)
        
        # Toggle voice recognition
        voice_shortcut = QShortcut(
            QKeySequence(self.config.get('settings.hotkey_mic', 'Ctrl+Alt+Space')), 
            self
        )
        voice_shortcut.activated.connect(self.toggle_voice_recognition)
    
    def toggle_window_visibility(self):
        """Toggle the visibility of the main window."""
        if self.isVisible():
            self.hide()
        else:
            self.show()
            self.activateWindow()
            self.raise_()
    
    def apply_theme(self):
        """Apply the current theme from config."""
        theme = self.config.get('settings.theme', 'dark')
        
        if theme == 'dark':
            self.setStyleSheet("""
                #mainWidget {
                    background: qlineargradient(
                        x1: 0, y1: 0, x2: 1, y2: 1,
                        stop: 0 #0f0c29, stop: 0.5 #302b63, stop: 1 #24243e
                    );
                    border-radius: 20px;
                    border: 1px solid rgba(255, 255, 255, 0.1);
                }
                QLabel, QTextEdit, QPushButton {
                    color: white;
                }
                QTextEdit {
                    background: rgba(255, 255, 255, 0.05);
                    border: 1px solid rgba(255, 255, 255, 0.1);
                    border-radius: 15px;
                    padding: 10px;
                }
                QPushButton {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #6a11cb, stop:1 #2575fc);
                    border: none;
                    padding: 8px 16px;
                    border-radius: 15px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #7a1bdb, stop:1 #3585ff);
                }
                QPushButton:pressed {
                    padding: 7px 15px;
                    margin: 1px;
                }
            """)
        # Add more theme options as needed
    
    def show_welcome_message(self):
        """Show a welcome message when the application starts."""
        welcome_msg = (
            f"{self.config.get('app_name', 'NOVA AI Assistant')} v{self.config.get('version', '1.0.0')}\n\n"
            "Say 'Hello' or click the mic button to get started.\n"
            "Try saying:\n"
            "• 'What time is it?'\n"
            "• 'Open browser'\n"
            "• 'Take a screenshot'\n"
            "• 'Tell me a joke'"
        )
        self.show_response(welcome_msg)


if __name__ == '__main__':
    import threading
    
    # Initialize the application
    app = QApplication(sys.argv)
    
    # Set application style
    app.setStyle(QStyleFactory.create('Fusion'))
    
    # Set application metadata
    app.setApplicationName("NOVA AI Assistant")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("NOVA")
    
    # Set application style
    app.setStyleSheet("""
        QMainWindow {
            background: transparent;
        }
        QToolTip {
            background-color: #2a2a2a;
            color: #ffffff;
            border: 1px solid #3a3a3a;
            padding: 5px;
            border-radius: 3px;
            opacity: 240;
        }
    """)
    
    window = VoiceAssistantUI()
    window.show()
    sys.exit(app.exec())
