import requests
from typing import Dict, List, Optional
from ..plugins import BasePlugin

class WeatherPlugin(BasePlugin):
    """Weather plugin for NOVA AI Assistant."""
    
    def __init__(self, app):
        super().__init__(app)
        self.name = "Weather"
        self.version = "1.0.0"
        self.api_key = self.config.get('api_keys', {}).get('openweathermap', '')
        self.base_url = "http://api.openweathermap.org/data/2.5/weather"
        self.units = "metric"  # or "imperial" for Fahrenheit
        
    def get_commands(self) -> Dict[str, dict]:
        return {
            "weather": {
                "description": "Get current weather for a location",
                "usage": "weather [city]"
            },
            "forecast": {
                "description": "Get weather forecast for a location",
                "usage": "forecast [city] [days]"
            }
        }
    
    def handle_command(self, command: str, args: List[str]) -> Optional[str]:
        if not self.enabled:
            return None
            
        if command == "weather":
            location = " ".join(args) if args else self._get_default_location()
            return self.get_weather(location)
            
        elif command == "forecast":
            if len(args) > 0:
                location = args[0]
                days = int(args[1]) if len(args) > 1 else 3
                return self.get_forecast(location, days)
            return "Please specify a location for the forecast."
            
        return None
    
    def on_voice_command(self, text: str) -> bool:
        text = text.lower()
        if "weather" in text or "temperature" in text or "forecast" in text:
            if "tomorrow" in text or "next week" in text or "forecast" in text:
                # This is a forecast request
                location = self._extract_location(text)
                days = 3  # Default to 3-day forecast
                if "week" in text:
                    days = 7
                response = self.get_forecast(location, days)
            else:
                # Current weather request
                location = self._extract_location(text)
                response = self.get_weather(location)
                
            if response:
                self.app.show_response(response)
                self.app.speak(response)
                return True
                
        return False
    
    def get_weather(self, location: str) -> str:
        """Get current weather for a location."""
        if not self.api_key:
            return "Weather API key not configured. Please set it in the settings."
            
        try:
            params = {
                'q': location,
                'appid': self.api_key,
                'units': self.units
            }
            
            response = requests.get(self.base_url, params=params)
            data = response.json()
            
            if response.status_code == 200:
                weather = data['weather'][0]['description']
                temp = data['main']['temp']
                humidity = data['main']['humidity']
                wind_speed = data['wind']['speed']
                city = data['name']
                country = data['sys'].get('country', '')
                
                return (
                    f"Current weather in {city}, {country}:\n"
                    f"🌡️ {temp}°C, {weather}\n"
                    f"💧 Humidity: {humidity}%\n"
                    f"💨 Wind: {wind_speed} m/s"
                )
            else:
                return f"Error getting weather: {data.get('message', 'Unknown error')}"
                
        except Exception as e:
            return f"Error getting weather: {str(e)}"
    
    def get_forecast(self, location: str, days: int = 3) -> str:
        """Get weather forecast for a location."""
        if not self.api_key:
            return "Weather API key not configured. Please set it in the settings."
            
        try:
            # For forecast, we need to use the forecast endpoint
            url = "http://api.openweathermap.org/data/2.5/forecast"
            params = {
                'q': location,
                'appid': self.api_key,
                'units': self.units,
                'cnt': days * 8  # 8 forecasts per day (3-hour intervals)
            }
            
            response = requests.get(url, params=params)
            data = response.json()
            
            if response.status_code == 200:
                city = data['city']['name']
                country = data['city'].get('country', '')
                forecasts = data['list']
                
                result = [f"{days}-day forecast for {city}, {country}:\n"]
                
                # Group by day
                from collections import defaultdict
                from datetime import datetime
                
                daily_forecasts = defaultdict(list)
                
                for forecast in forecasts:
                    dt = datetime.fromtimestamp(forecast['dt'])
                    date_str = dt.strftime('%A, %b %d')
                    daily_forecasts[date_str].append(forecast)
                
                # Get one forecast per day (midday if available)
                for date_str, day_forecasts in list(daily_forecasts.items())[:days]:
                    # Get the forecast closest to midday
                    midday_forecast = min(
                        day_forecasts,
                        key=lambda x: abs(int(x['dt_txt'].split()[1].split(':')[0]) - 12)
                    )
                    
                    temp = midday_forecast['main']['temp']
                    weather = midday_forecast['weather'][0]['description']
                    
                    result.append(f"{date_str}: {weather}, {temp}°C")
                
                return "\n".join(result)
            else:
                return f"Error getting forecast: {data.get('message', 'Unknown error')}"
                
        except Exception as e:
            return f"Error getting forecast: {str(e)}"
    
    def _extract_location(self, text: str) -> str:
        """Extract location from voice command text."""
        # Simple location extraction - in a real app, use NLP for better accuracy
        words = text.split()
        location_keywords = ['in', 'at', 'for', 'weather', 'forecast', 'temperature']
        
        # Find the index of the last location keyword
        last_keyword_index = max(
            (i for i, word in enumerate(words) if word in location_keywords),
            default=-1
        )
        
        if last_keyword_index >= 0 and last_keyword_index + 1 < len(words):
            return " ".join(words[last_keyword_index + 1:])
        
        # Default to a common location if none specified
        return self._get_default_location()
    
    def _get_default_location(self) -> str:
        """Get the default location from config or use a sensible default."""
        return self.config.get('weather', {}).get('default_location', 'London')
