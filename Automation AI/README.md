# NOVA AI Assistant

A modern, AI-powered OS automation assistant with voice control and system integration.

![NOVA AI Assistant](https://i.imgur.com/example-screenshot.png)

## Features

- 🎤 Voice command recognition
- 💻 System resource monitoring (CPU, RAM, Disk)
- 🖥️ Modern, animated UI with dark theme
- 🚀 Quick access to system tools
- 📸 Screenshot capture
- 🌐 Web browser integration
- 📂 File explorer integration
- 🔊 Volume control
- 🖱️ Draggable and resizable interface
- 📌 System tray integration
- 🖥️ Cross-platform support (Windows, macOS, Linux)

## Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/nova-ai-assistant.git
cd nova-ai-assistant
```

2. Install the required dependencies:
```bash
pip install -r requirements.txt
```

## Usage

Run the application:
```bash
python simple_ai.py
```

### Voice Commands
- "Open browser" - Opens your default web browser
- "Open file explorer" - Opens the file explorer
- "Take a screenshot" - Captures and saves a screenshot
- "Adjust volume" - Opens volume controls
- "What's the time?" - Tells the current time
- "What's the date?" - Tells the current date
- "Search [query]" - Performs a web search
- "Open [application]" - Tries to open the specified application
- "Exit" or "Close" - Hides the application to system tray

### System Tray
- Right-click the system tray icon to show/hide the application or exit
- Left-click to toggle the main window visibility

## Customization

You can customize the following aspects of the assistant:

1. **UI Colors**: Modify the gradient colors in `simple_ai.py`
2. **Hotkeys**: Add global hotkeys for quick access
3. **Voice Commands**: Extend the `process_voice_command` method
4. **Plugins**: Add new functionality through the plugin system

## Requirements

- Python 3.8+
- See `requirements.txt` for Python package dependencies

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
