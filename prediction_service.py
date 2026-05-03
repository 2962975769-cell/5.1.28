import numpy as np
from datetime import datetime, timedelta
from models import db, Plant, CareLog, Prediction, WeatherData
from weather_service import WeatherService

try:
    import tensorflow as tf
    from tensorflow.keras.models import Sequential
    from tensorflow.keras.layers import LSTM, Dense, Dropout
    from tensorflow.keras.optimizers import Adam
    TENSORFLOW_AVAILABLE = True
except ImportError:
    TENSORFLOW_AVAILABLE = False
    print("TensorFlow not available. Using fallback prediction method.")

class PlantPredictionService:
    def __init__(self, app=None):
        self.app = app
        self.lstm_model = None
        self.weather_service = None
        
        if app is not None:
            self.init_app(app)
    
    def init_app(self, app):
        self.app = app
        self.weather_service = WeatherService(app)
        self._initialize_model()
    
    def _initialize_model(self):
        if TENSORFLOW_AVAILABLE:
            try:
                self.lstm_model = self._build_lstm_model()
            except Exception as e:
                print(f"Error initializing LSTM model: {e}")
                self.lstm_model = None
    
    def _build_lstm_model(self, input_shape=(10, 6)):
        model = Sequential([
            LSTM(64, return_sequences=True, input_shape=input_shape),
            Dropout(0.2),
            LSTM(32, return_sequences=False),
            Dropout(0.2),
            Dense(16, activation='relu'),
            Dense(2, activation='sigmoid')
        ])
        
        model.compile(
            optimizer=Adam(learning_rate=0.001),
            loss='binary_crossentropy',
            metrics=['accuracy']
        )
        
        return model
    
    def _prepare_features(self, plant, weather_data, care_logs):
        features = []
        
        species_map = {
            'rose': 0.8,
            'tomato': 0.7,
            'basil': 0.5,
            'orchid': 0.9,
            'succulent': 0.3,
            'fern': 0.6,
            'lavender': 0.4,
            'other': 0.5
        }
        
        light_map = {
            'full_sun': 1.0,
            'partial_sun': 0.6,
            'shade': 0.2
        }
        
        species_risk = species_map.get(plant.species.lower(), 0.5)
        light_value = light_map.get(plant.light_condition, 0.5)
        
        if not weather_data:
            weather_data = self.weather_service.get_weather_forecast(
                plant.latitude, plant.longitude, days=3
            )
        
        if not care_logs:
            care_logs = CareLog.query.filter_by(plant_id=plant.id).order_by(
                CareLog.created_at.desc()
            ).limit(10).all()
        
        for i, weather in enumerate(weather_data[:10]):
            log = care_logs[i] if i < len(care_logs) else None
            
            soil_moisture = plant.soil_moisture if plant.soil_moisture else 50
            if log:
                soil_moisture = log.soil_moisture_after if log.soil_moisture_after else soil_moisture
            
            last_water_days = 7
            for j, log_item in enumerate(care_logs):
                if log_item.action == 'water':
                    delta = datetime.now() - log_item.created_at
                    last_water_days = max(0, min(7, delta.days))
                    break
            
            pest_historical_risk = 0.3
            watering_need_base = 0.5
            
            if weather['humidity'] > 80:
                pest_historical_risk += 0.2
            if weather['temperature'] > 30:
                pest_historical_risk += 0.15
                watering_need_base += 0.2
            if weather['precipitation'] > 0:
                watering_need_base -= 0.3
            
            feature_vector = [
                species_risk,
                light_value,
                soil_moisture / 100.0,
                weather['temperature'] / 40.0,
                weather['humidity'] / 100.0,
                last_water_days / 7.0
            ]
            
            features.append(feature_vector)
        
        while len(features) < 10:
            features.append(features[-1] if features else [0.5] * 6)
        
        return np.array(features), pest_historical_risk, watering_need_base
    
    def _predict_with_lstm(self, features):
        if not TENSORFLOW_AVAILABLE or self.lstm_model is None:
            return None
        
        try:
            input_data = np.expand_dims(features, axis=0)
            prediction = self.lstm_model.predict(input_data, verbose=0)
            return prediction[0]
        except Exception as e:
            print(f"LSTM prediction error: {e}")
            return None
    
    def _predict_with_rule_based(self, features, pest_base_risk, watering_base_need):
        pest_risk = pest_base_risk
        watering_need = watering_base_need
        
        for feature in features:
            species_risk = feature[0]
            soil_moisture = feature[2]
            temperature = feature[3]
            humidity = feature[4]
            last_water = feature[5]
            
            if species_risk > 0.7:
                pest_risk += 0.15
            
            if humidity > 0.8:
                pest_risk += 0.2
            
            if temperature > 0.75:
                pest_risk += 0.1
                watering_need += 0.15
            
            if soil_moisture < 0.4:
                watering_need += 0.25
            elif soil_moisture > 0.8:
                watering_need -= 0.2
            
            if last_water > 0.5:
                watering_need += 0.15
        
        pest_risk = min(1.0, max(0.0, pest_risk))
        watering_need = min(1.0, max(0.0, watering_need))
        
        return [pest_risk, watering_need]
    
    def predict_plant_health(self, plant_id):
        plant = Plant.query.get(plant_id)
        if not plant:
            return None
        
        weather_data = self.weather_service.get_weather_forecast(
            plant.latitude, plant.longitude, days=3
        )
        
        care_logs = CareLog.query.filter_by(plant_id=plant.id).order_by(
            CareLog.created_at.desc()
        ).limit(10).all()
        
        features, pest_base, watering_base = self._prepare_features(
            plant, weather_data, care_logs
        )
        
        lstm_prediction = self._predict_with_lstm(features)
        
        if lstm_prediction is not None:
            pest_risk = lstm_prediction[0]
            watering_need = lstm_prediction[1]
        else:
            rule_based = self._predict_with_rule_based(features, pest_base, watering_base)
            pest_risk = rule_based[0]
            watering_need = rule_based[1]
        
        if pest_risk > 0.7:
            risk_level = 'high'
        elif pest_risk > 0.4:
            risk_level = 'medium'
        else:
            risk_level = 'low'
        
        prediction_date = datetime.now() + timedelta(days=3)
        
        existing = Prediction.query.filter_by(
            plant_id=plant.id,
            prediction_date=prediction_date.date()
        ).first()
        
        if existing:
            existing.pest_risk = pest_risk
            existing.watering_need = watering_need
            existing.risk_level = risk_level
        else:
            prediction = Prediction(
                plant_id=plant.id,
                prediction_date=prediction_date,
                pest_risk=pest_risk,
                watering_need=watering_need,
                risk_level=risk_level
            )
            db.session.add(prediction)
        
        db.session.commit()
        
        return {
            'plant_id': plant.id,
            'plant_name': plant.name,
            'prediction_date': prediction_date.isoformat(),
            'pest_risk': float(pest_risk),
            'watering_need': float(watering_need),
            'risk_level': risk_level,
            'recommendations': self._generate_recommendations(pest_risk, watering_need, plant)
        }
    
    def _generate_recommendations(self, pest_risk, watering_need, plant):
        recommendations = []
        
        if pest_risk > 0.7:
            recommendations.append({
                'type': 'pest',
                'priority': 'high',
                'message': f'High pest risk detected for {plant.name}. Inspect leaves daily for signs of infestation.'
            })
        elif pest_risk > 0.4:
            recommendations.append({
                'type': 'pest',
                'priority': 'medium',
                'message': f'Moderate pest risk for {plant.name}. Consider preventive measures like neem oil.'
            })
        
        if watering_need > 0.7:
            recommendations.append({
                'type': 'water',
                'priority': 'high',
                'message': f'{plant.name} needs urgent watering. Soil moisture is critically low.'
            })
        elif watering_need > 0.4:
            recommendations.append({
                'type': 'water',
                'priority': 'medium',
                'message': f'{plant.name} will need watering soon. Check soil moisture in the next 24 hours.'
            })
        else:
            recommendations.append({
                'type': 'water',
                'priority': 'low',
                'message': f'{plant.name} has adequate moisture. Continue regular monitoring.'
            })
        
        return recommendations
    
    def predict_all_plants(self):
        plants = Plant.query.all()
        results = []
        
        for plant in plants:
            try:
                prediction = self.predict_plant_health(plant.id)
                if prediction:
                    results.append(prediction)
            except Exception as e:
                print(f"Error predicting plant {plant.id}: {e}")
        
        return results
    
    def get_heatmap_data(self, days=7):
        plants = Plant.query.all()
        heatmap_data = []
        
        for plant in plants:
            predictions = Prediction.query.filter_by(
                plant_id=plant.id
            ).order_by(Prediction.prediction_date.desc()).limit(days).all()
            
            if predictions:
                plant_data = {
                    'plant_id': plant.id,
                    'name': plant.name,
                    'latitude': plant.latitude,
                    'longitude': plant.longitude,
                    'location_type': plant.location_type,
                    'daily_data': []
                }
                
                for pred in reversed(predictions):
                    plant_data['daily_data'].append({
                        'date': pred.prediction_date.isoformat(),
                        'pest_risk': float(pred.pest_risk),
                        'watering_need': float(pred.watering_need),
                        'risk_level': pred.risk_level
                    })
                
                heatmap_data.append(plant_data)
        
        return heatmap_data
