import json
import os
import platform
import subprocess
import webbrowser
from pathlib import Path
from typing import Dict, Any, Optional, List

class ConfigManager:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ConfigManager, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if not self._initialized:
            self.config_path = self._get_config_path()
            self.config = self._load_config()
            self._initialized = True
    
    def _get_config_path(self) -> Path:
        """Get the path to the config file, creating it if it doesn't exist."""
        config_dir = Path.home() / ".nova_ai"
        config_dir.mkdir(exist_ok=True)
        return config_dir / "config.json"
    
    def _load_config(self) -> Dict[str, Any]:
        """Load the configuration from file or create a default one."""
        if self.config_path.exists():
            try:
                with open(self.config_path, 'r') as f:
                    return json.load(f)
            except json.JSONDecodeError:
                # If the config is corrupted, create a new one
                return self._create_default_config()
        return self._create_default_config()
    
    def _create_default_config(self) -> Dict[str, Any]:
        """Create a default configuration."""
        default_config = {
            "app_name": "NOVA AI Assistant",
            "version": "1.0.0",
            "settings": {
                "theme": "dark",
                "hotkey_show": "Ctrl+Alt+N",
                "hotkey_mic": "Ctrl+Alt+Space",
                "start_minimized": False,
                "voice_speed": 175,
                "voice_volume": 0.9,
                "default_browser": "default"
            },
            "custom_commands": {
                "greeting": "Hello! How can I assist you today?",
                "unknown_command": "I'm not sure how to help with that.",
                "exit_message": "Goodbye! Have a great day!"
            },
            "applications": {
                "browser": "default",
                "terminal": "cmd.exe" if platform.system() == "Windows" else "terminal",
                "file_manager": "explorer.exe" if platform.system() == "Windows" else "nautilus",
                "text_editor": "notepad.exe" if platform.system() == "Windows" else "gedit"
            },
            "shortcuts": {
                "screenshot": "Win+Shift+S" if platform.system() == "Windows" else "PrtScn",
                "volume_up": "Ctrl+Alt+Up",
                "volume_down": "Ctrl+Alt+Down",
                "mute": "Ctrl+Alt+M"
            },
            "api_keys": {
                "openweathermap": "",
                "wolframalpha": ""
            },
            "plugins": [
                "weather",
                "calculator",
                "reminder",
                "news"
            ]
        }
        
        # Save the default config
        with open(self.config_path, 'w') as f:
            json.dump(default_config, f, indent=4)
            
        return default_config
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get a configuration value using dot notation."""
        keys = key.split('.')
        value = self.config
        
        try:
            for k in keys:
                value = value[k]
            return value
        except (KeyError, TypeError):
            return default
    
    def set(self, key: str, value: Any) -> None:
        """Set a configuration value using dot notation."""
        keys = key.split('.')
        config = self.config
        
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
            
        config[keys[-1]] = value
        self._save_config()
    
    def _save_config(self) -> None:
        """Save the current configuration to file."""
        with open(self.config_path, 'w') as f:
            json.dump(self.config, f, indent=4)


def open_application(app_name: str) -> bool:
    """Open an application by name."""
    config = ConfigManager()
    app_name = app_name.lower()
    
    # Check if it's a known application
    known_apps = {
        'browser': config.get('applications.browser'),
        'terminal': config.get('applications.terminal'),
        'file manager': config.get('applications.file_manager'),
        'text editor': config.get('applications.text_editor'),
        'notepad': 'notepad.exe' if platform.system() == 'Windows' else 'gedit',
        'calculator': 'calc.exe' if platform.system() == 'Windows' else 'gnome-calculator',
        'paint': 'mspaint.exe' if platform.system() == 'Windows' else 'kolourpaint',
        'word': 'winword.exe',
        'excel': 'excel.exe',
        'powerpoint': 'powerpnt.exe',
        'chrome': 'chrome.exe',
        'firefox': 'firefox',
        'edge': 'msedge.exe',
        'settings': 'ms-settings:' if platform.system() == 'Windows' else 'gnome-control-center',
        'command prompt': 'cmd.exe',
        'powershell': 'powershell.exe',
    }
    
    # Try to find the app in known applications
    if app_name in known_apps:
        app_path = known_apps[app_name]
        if app_path == 'default':
            if 'browser' in app_name:
                webbrowser.open('')
                return True
            return False
        
        try:
            if platform.system() == 'Windows':
                os.startfile(app_path) if not app_path.startswith('http') else webbrowser.open(app_path)
            elif platform.system() == 'Darwin':  # macOS
                subprocess.Popen(['open', app_path])
            else:  # Linux
                subprocess.Popen([app_path])
            return True
        except Exception as e:
            print(f"Error opening {app_name}: {e}")
            return False
    
    # Try to open with system's default handler
    try:
        if platform.system() == 'Windows':
            os.startfile(app_name)
        elif platform.system() == 'Darwin':
            subprocess.Popen(['open', app_name])
        else:
            subprocess.Popen(['xdg-open', app_name])
        return True
    except Exception as e:
        print(f"Error opening {app_name}: {e}")
        return False


def get_system_info() -> Dict[str, Any]:
    """Get system information."""
    import psutil
    
    try:
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        # Get network status
        net_status = False
        try:
            import socket
            socket.create_connection(("www.google.com", 80), timeout=2)
            net_status = True
        except OSError:
            pass
        
        # Get battery status if available
        battery = None
        if hasattr(psutil, 'sensors_battery'):
            battery = psutil.sensors_battery()
        
        return {
            'cpu_percent': cpu_percent,
            'memory_percent': memory.percent,
            'disk_percent': disk.percent,
            'network_status': net_status,
            'battery': {
                'percent': battery.percent if battery else None,
                'power_plugged': battery.power_plugged if battery else None,
                'time_left': battery.secsleft if battery and hasattr(battery, 'secsleft') else None
            } if battery else None,
            'platform': platform.system(),
            'platform_version': platform.version(),
            'machine': platform.machine(),
            'processor': platform.processor()
        }
    except Exception as e:
        print(f"Error getting system info: {e}")
        return {}


def format_bytes(size: int) -> str:
    """Format bytes to human-readable format."""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size < 1024.0:
            return f"{size:.1f} {unit}"
        size /= 1024.0
    return f"{size:.1f} PB"
