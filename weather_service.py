# weather_service.py
import requests
import random
from datetime import datetime
from database import SessionLocal
from models import WeatherData

class WeatherService:
    def __init__(self, api_key):
        self.api_key = api_key
        self.base_url = "http://api.openweathermap.org/data/2.5/weather"
        
        # Predefined weather scenarios for assignment scoring
        self.weather_scenarios = [
            {
                'name': 'Perfect Conditions',
                'delivery_impact_score': 1.0,
                'weather_severity': 'Low',
                'suitable_vehicles': ['drone', 'e_bike', 'electric_truck', 'crowdsourced'],
                'description': 'Clear skies, optimal delivery conditions'
            },
            {
                'name': 'Light Rain',
                'delivery_impact_score': 3.5,
                'weather_severity': 'Medium',
                'suitable_vehicles': ['e_bike', 'electric_truck', 'crowdsourced'],
                'description': 'Light precipitation, drones not suitable'
            },
            {
                'name': 'Heavy Weather',
                'delivery_impact_score': 7.0,
                'weather_severity': 'High',
                'suitable_vehicles': ['electric_truck', 'crowdsourced'],
                'description': 'Severe weather, only enclosed vehicles suitable'
            },
            {
                'name': 'Windy Conditions',
                'delivery_impact_score': 4.5,
                'weather_severity': 'Medium',
                'suitable_vehicles': ['e_bike', 'electric_truck', 'crowdsourced'],
                'description': 'High winds, affects drone stability'
            },
            {
                'name': 'Extreme Weather',
                'delivery_impact_score': 9.0,
                'weather_severity': 'High',
                'suitable_vehicles': ['electric_truck'],
                'description': 'Extreme conditions, only heavy vehicles safe'
            }
        ]
    
    def get_weather_by_city(self, city):
        """Fetch real weather data for display purposes"""
        params = {
            'q': city,
            'appid': self.api_key,
            'units': 'metric'
        }
        
        try:
            response = requests.get(self.base_url, params=params)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            print(f"Weather API error: {e}")
            return None
    
    def get_random_weather_scenario(self):
        """Get a random weather scenario for assignment scoring"""
        return random.choice(self.weather_scenarios)
    
    def store_weather_data(self, city, weather_data):
        """Store weather data with random scenario for assignment"""
        if not weather_data:
            return None
        
        db = SessionLocal()
        try:
            # Get random weather scenario for assignment
            scenario = self.get_random_weather_scenario()
            
            # Create weather record with real API data + random scenario
            weather_record = WeatherData(
                location=city,
                latitude=weather_data.get('coord', {}).get('lat'),
                longitude=weather_data.get('coord', {}).get('lon'),
                temperature=weather_data.get('main', {}).get('temp'),
                humidity=weather_data.get('main', {}).get('humidity'),
                wind_speed=weather_data.get('wind', {}).get('speed', 0) * 3.6,
                wind_direction=self.get_wind_direction(weather_data.get('wind', {}).get('deg', 0)),
                weather_condition=weather_data.get('weather', [{}])[0].get('main', 'Unknown'),
                visibility=weather_data.get('visibility', 10000) / 1000,
                pressure=weather_data.get('main', {}).get('pressure'),
                precipitation=weather_data.get('rain', {}).get('1h', 0) + weather_data.get('snow', {}).get('1h', 0),
                
                # Use hardcoded scenario values for assignment
                weather_severity=scenario['weather_severity'],
                delivery_impact_score=scenario['delivery_impact_score'],
                api_source="OpenWeatherMap + Hardcoded Scenario"
            )
            
            db.add(weather_record)
            db.commit()
            
            # Return data as dictionary with scenario info
            weather_info = {
                'id': weather_record.id,
                'condition': weather_record.weather_condition,
                'temperature': weather_record.temperature,
                'severity': weather_record.weather_severity,
                'impact_score': weather_record.delivery_impact_score,
                'scenario_name': scenario['name'],
                'scenario_description': scenario['description'],
                'suitable_vehicles': scenario['suitable_vehicles']
            }
            
            return weather_info
            
        except Exception as e:
            print(f"Error storing weather data: {e}")
            db.rollback()
            return None
        finally:
            db.close()
    
    def get_wind_direction(self, degrees):
        """Convert wind degrees to direction"""
        directions = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE",
                     "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"]
        index = round(degrees / 22.5) % 16
        return directions[index]
