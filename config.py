import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'green-plant-care-secret-key-2024'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(os.path.dirname(__file__), 'green_care.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
    
    WEATHER_API_KEY = os.environ.get('WEATHER_API_KEY') or 'your_openweathermap_api_key'
    WEATHER_API_URL = 'https://api.openweathermap.org/data/2.5/forecast'
    
    SOCKETIO_ASYNC_MODE = 'threading'
    CORS_HEADERS = 'Content-Type'
