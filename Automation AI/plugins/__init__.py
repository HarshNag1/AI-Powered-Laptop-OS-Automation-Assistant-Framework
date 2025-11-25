"""
NOVA AI Assistant - Plugins Package

This package contains all the plugins for the NOVA AI Assistant.
Each plugin should be a subclass of BasePlugin and implement the required methods.
"""
from pathlib import Path
from typing import Dict, Any, List, Optional, Type
import importlib.util
import inspect
import sys
import os

class BasePlugin:
    """Base class for all NOVA AI Assistant plugins."""
    
    def __init__(self, app):
        """Initialize the plugin with a reference to the main application."""
        self.app = app
        self.config = app.config if hasattr(app, 'config') else {}
        self.name = self.__class__.__name__
        self.version = "1.0.0"
        self.enabled = True
        
    def activate(self):
        """Called when the plugin is activated."""
        self.enabled = True
        
    def deactivate(self):
        """Called when the plugin is deactivated."""
        self.enabled = False
        
    def get_commands(self) -> Dict[str, dict]:
        """
        Return a dictionary of commands that this plugin handles.
        
        Returns:
            Dict[str, dict]: A dictionary where keys are command names and values are
                           dictionaries containing 'description' and 'usage' strings.
        """
        return {}
        
    def handle_command(self, command: str, args: List[str]) -> str:
        """
        Handle a command.
        
        Args:
            command (str): The command to handle.
            args (List[str]): List of arguments for the command.
            
        Returns:
            str: The response to the command, or None if the command is not handled.
        """
        return None
        
    def on_voice_command(self, text: str) -> bool:
        """
        Process voice command text.
        
        Args:
            text (str): The recognized voice command text.
            
        Returns:
            bool: True if the command was handled, False otherwise.
        """
        return False
        
    def on_startup(self):
        """Called when the application starts up."""
        pass
        
    def on_shutdown(self):
        """Called when the application shuts down."""
        pass


def load_plugins(plugin_dir: str, app) -> Dict[str, BasePlugin]:
    """
    Load all plugins from the specified directory.
    
    Args:
        plugin_dir (str): Path to the directory containing plugin modules.
        app: The main application instance.
        
    Returns:
        Dict[str, BasePlugin]: A dictionary of loaded plugins, with plugin names as keys.
    """
    plugins = {}
    plugin_dir = Path(plugin_dir)
    
    if not plugin_dir.exists():
        plugin_dir.mkdir(parents=True, exist_ok=True)
        return plugins
    
    # Add the plugin directory to the Python path
    if str(plugin_dir) not in sys.path:
        sys.path.insert(0, str(plugin_dir))
    
    # Find all Python files in the plugin directory
    for filename in plugin_dir.glob("*.py"):
        if filename.name == "__init__.py":
            continue
            
        module_name = filename.stem
        
        try:
            # Import the module
            spec = importlib.util.spec_from_file_location(module_name, filename)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            
            # Find all classes that inherit from BasePlugin
            for name, obj in inspect.getmembers(module, inspect.isclass):
                if issubclass(obj, BasePlugin) and obj != BasePlugin:
                    # Create an instance of the plugin
                    plugin = obj(app)
                    plugins[plugin.name] = plugin
                    print(f"Loaded plugin: {plugin.name} v{plugin.version}")
                    
        except Exception as e:
            print(f"Error loading plugin {filename}: {e}")
    
    return plugins
