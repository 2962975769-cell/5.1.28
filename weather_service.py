import requests
from datetime import datetime, timedelta
from flask import current_app
from models import db, WeatherData

class WeatherService:
    def __init__(self, app=None):
        self.app = app
        if app is not None:
            self.init_app(app)
    
    def init_app(self, app):
        self.app = app
    
    def get_weather_forecast(self, latitude, longitude, days=3):
        api_key = self.app.config.get('WEATHER_API_KEY')
        api_url = self.app.config.get('WEATHER_API_URL', 'https://api.openweathermap.org/data/2.5/forecast')
        
        if not api_key or api_key == 'your_openweathermap_api_key':
            return self._get_mock_weather_data(latitude, longitude, days)
        
        try:
            params = {
                'lat': latitude,
                'lon': longitude,
                'appid': api_key,
                'units': 'metric',
                'cnt': days * 8
            }
            
            response = requests.get(api_url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            forecast = []
            for item in data.get('list', []):
                forecast.append({
                    'datetime': datetime.fromtimestamp(item['dt']),
                    'temperature': item['main']['temp'],
                    'humidity': item['main']['humidity'],
                    'precipitation': item.get('rain', {}).get('3h', 0) or item.get('snow', {}).get('3h', 0),
                    'wind_speed': item['wind']['speed'],
                    'weather_condition': item['weather'][0]['main']
                })
            
            self._save_weather_data(latitude, longitude, forecast)
            return forecast
            
        except Exception as e:
            print(f"Weather API error: {e}")
            return self._get_mock_weather_data(latitude, longitude, days)
    
    def _get_mock_weather_data(self, latitude, longitude, days):
        forecast = []
        now = datetime.now()
        
        for day in range(days):
            for hour in [0, 3, 6, 9, 12, 15, 18, 21]:
                dt = now + timedelta(days=day, hours=hour - now.hour)
                
                base_temp = 25
                temp_variation = -10 if hour < 6 else (10 if hour < 12 else (15 if hour < 18 else 5))
                temp = base_temp + temp_variation + (day * 0.5)
                
                humidity = 60 + (20 if hour < 9 else -10 if hour > 18 else 0)
                precipitation = 0.2 if day == 2 and 12 <= hour <= 18 else 0
                
                forecast.append({
                    'datetime': dt,
                    'temperature': round(temp, 1),
                    'humidity': round(humidity),
                    'precipitation': precipitation,
                    'wind_speed': round(2.5 + (day * 0.3), 1),
                    'weather_condition': 'Rain' if precipitation > 0 else 'Clear'
                })
        
        self._save_weather_data(latitude, longitude, forecast)
        return forecast
    
    def _save_weather_data(self, latitude, longitude, forecast):
        try:
            for item in forecast:
                existing = WeatherData.query.filter_by(
                    latitude=latitude,
                    longitude=longitude,
                    date=item['datetime']
                ).first()
                
                if not existing:
                    weather_data = WeatherData(
                        latitude=latitude,
                        longitude=longitude,
                        date=item['datetime'],
                        temperature=item['temperature'],
                        humidity=item['humidity'],
                        precipitation=item['precipitation'],
                        wind_speed=item['wind_speed'],
                        weather_condition=item['weather_condition']
                    )
                    db.session.add(weather_data)
            
            db.session.commit()
        except Exception as e:
            print(f"Error saving weather data: {e}")
            db.session.rollback()
    
    def get_daily_weather_summary(self, latitude, longitude, days=3):
        forecast = self.get_weather_forecast(latitude, longitude, days)
        
        daily_summary = {}
        for item in forecast:
            date_key = item['datetime'].date()
            if date_key not in daily_summary:
                daily_summary[date_key] = {
                    'date': date_key,
                    'temperatures': [],
                    'humidities': [],
                    'precipitations': [],
                    'wind_speeds': [],
                    'weather_conditions': []
                }
            
            daily_summary[date_key]['temperatures'].append(item['temperature'])
            daily_summary[date_key]['humidities'].append(item['humidity'])
            daily_summary[date_key]['precipitations'].append(item['precipitation'])
            daily_summary[date_key]['wind_speeds'].append(item['wind_speed'])
            daily_summary[date_key]['weather_conditions'].append(item['weather_condition'])
        
        result = []
        for date_key in sorted(daily_summary.keys()):
            data = daily_summary[date_key]
            result.append({
                'date': date_key.isoformat(),
                'avg_temperature': round(sum(data['temperatures']) / len(data['temperatures']), 1),
                'min_temperature': round(min(data['temperatures']), 1),
                'max_temperature': round(max(data['temperatures']), 1),
                'avg_humidity': round(sum(data['humidities']) / len(data['humidities'])),
                'total_precipitation': round(sum(data['precipitations']), 1),
                'avg_wind_speed': round(sum(data['wind_speeds']) / len(data['wind_speeds']), 1),
                'dominant_condition': max(set(data['weather_conditions']), key=data['weather_conditions'].count)
            })
        
        return result
