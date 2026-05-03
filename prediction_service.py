import numpy as np
import random
from datetime import datetime, timedelta
from collections import defaultdict
from models import db, Plant, CareLog, Prediction, WeatherData
from weather_service import WeatherService

try:
    import tensorflow as tf
    from tensorflow.keras.models import Sequential, load_model
    from tensorflow.keras.layers import LSTM, Dense, Dropout, Bidirectional, BatchNormalization
    from tensorflow.keras.optimizers import Adam
    from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau
    from tensorflow.keras import backend as K
    TENSORFLOW_AVAILABLE = True
except ImportError:
    TENSORFLOW_AVAILABLE = False
    print("TensorFlow not available. Using advanced rule-based prediction with historical simulation.")


class PlantPredictionService:
    def __init__(self, app=None):
        self.app = app
        self.lstm_model = None
        self.weather_service = None
        self.model_trained = False
        self.historical_data_cache = {}
        
        if app is not None:
            self.init_app(app)
    
    def init_app(self, app):
        self.app = app
        self.weather_service = WeatherService(app)
        self._initialize_model()
    
    def _initialize_model(self):
        if TENSORFLOW_AVAILABLE:
            try:
                self.lstm_model = self._build_enhanced_lstm_model()
                self._train_model_with_synthetic_data()
            except Exception as e:
                print(f"Error initializing LSTM model: {e}")
                import traceback
                traceback.print_exc()
                self.lstm_model = None
    
    def _build_enhanced_lstm_model(self, input_shape=(14, 8)):
        model = Sequential([
            Bidirectional(LSTM(128, return_sequences=True, kernel_initializer='he_normal'), 
                         input_shape=input_shape),
            BatchNormalization(),
            Dropout(0.3),
            
            Bidirectional(LSTM(64, return_sequences=True, kernel_initializer='he_normal')),
            BatchNormalization(),
            Dropout(0.2),
            
            LSTM(32, return_sequences=False, kernel_initializer='he_normal'),
            BatchNormalization(),
            Dropout(0.2),
            
            Dense(64, activation='relu', kernel_initializer='he_normal'),
            BatchNormalization(),
            Dropout(0.15),
            
            Dense(32, activation='relu', kernel_initializer='he_normal'),
            BatchNormalization(),
            
            Dense(16, activation='relu', kernel_initializer='he_normal'),
            
            Dense(2, activation='sigmoid')
        ])
        
        model.compile(
            optimizer=Adam(learning_rate=0.001, clipnorm=1.0),
            loss='binary_crossentropy',
            metrics=['accuracy', self._f1_score]
        )
        
        return model
    
    def _f1_score(self, y_true, y_pred):
        true_positives = K.sum(K.round(K.clip(y_true * y_pred, 0, 1)))
        possible_positives = K.sum(K.round(K.clip(y_true, 0, 1)))
        predicted_positives = K.sum(K.round(K.clip(y_pred, 0, 1)))
        precision = true_positives / (predicted_positives + K.epsilon())
        recall = true_positives / (possible_positives + K.epsilon())
        return 2 * (precision * recall) / (precision + recall + K.epsilon())
    
    def _generate_synthetic_training_data(self, n_samples=5000):
        np.random.seed(42)
        random.seed(42)
        
        sequence_length = 14
        n_features = 8
        
        X = np.zeros((n_samples, sequence_length, n_features))
        y = np.zeros((n_samples, 2))
        
        species_profiles = {
            'rose': {'base_pest_risk': 0.7, 'water_need': 0.6, 'stress_sensitivity': 1.3},
            'tomato': {'base_pest_risk': 0.6, 'water_need': 0.7, 'stress_sensitivity': 1.2},
            'basil': {'base_pest_risk': 0.4, 'water_need': 0.5, 'stress_sensitivity': 1.0},
            'orchid': {'base_pest_risk': 0.8, 'water_need': 0.3, 'stress_sensitivity': 1.5},
            'succulent': {'base_pest_risk': 0.2, 'water_need': 0.2, 'stress_sensitivity': 0.8},
            'fern': {'base_pest_risk': 0.5, 'water_need': 0.8, 'stress_sensitivity': 1.1},
            'lavender': {'base_pest_risk': 0.3, 'water_need': 0.4, 'stress_sensitivity': 0.9},
            'other': {'base_pest_risk': 0.5, 'water_need': 0.5, 'stress_sensitivity': 1.0}
        }
        
        for i in range(n_samples):
            species_keys = list(species_profiles.keys())
            selected_species = random.choice(species_keys)
            profile = species_profiles[selected_species]
            
            light_condition = random.choice([0.2, 0.5, 1.0])
            
            sequence_features = []
            cumulative_pest_stress = 0
            cumulative_water_stress = 0
            
            for day in range(sequence_length):
                temperature = np.random.normal(25, 8)
                humidity = np.random.normal(60, 20)
                precipitation = np.random.exponential(2) if random.random() < 0.3 else 0
                
                soil_moisture = np.random.normal(50, 25)
                soil_moisture = max(0, min(100, soil_moisture + precipitation * 5))
                
                days_since_water = random.randint(0, 7)
                
                temp_stress = max(0, (temperature - 28) / 12) if temperature > 28 else max(0, (18 - temperature) / 12)
                humidity_stress = max(0, (humidity - 75) / 25) if humidity > 75 else max(0, (45 - humidity) / 30)
                moisture_stress = max(0, (70 - soil_moisture) / 70) if soil_moisture < 70 else max(0, (soil_moisture - 85) / 15)
                
                days_since_care = min(days_since_water / 7, 1.0)
                
                feature_vector = [
                    profile['base_pest_risk'],
                    light_condition,
                    soil_moisture / 100.0,
                    temperature / 50.0,
                    humidity / 100.0,
                    days_since_water / 7.0,
                    temp_stress + humidity_stress,
                    days_since_care
                ]
                
                sequence_features.append(feature_vector)
                
                cumulative_pest_stress += temp_stress * 0.3 + humidity_stress * 0.4 + days_since_care * 0.3
                cumulative_water_stress += moisture_stress * 0.6 + days_since_care * 0.4
            
            X[i] = np.array(sequence_features)
            
            avg_temp_stress = np.mean([f[6] for f in sequence_features])
            avg_moisture = np.mean([f[2] for f in sequence_features])
            avg_days_since_water = np.mean([f[5] for f in sequence_features])
            
            final_pest_risk = profile['base_pest_risk'] * profile['stress_sensitivity']
            final_pest_risk += avg_temp_stress * 0.3
            final_pest_risk += cumulative_pest_stress * 0.15
            final_pest_risk += random.gauss(0, 0.08)
            final_pest_risk = min(1.0, max(0.0, final_pest_risk))
            
            final_water_need = profile['water_need']
            final_water_need += (1 - avg_moisture) * 0.6
            final_water_need += avg_days_since_water * 0.4
            final_water_need += cumulative_water_stress * 0.2
            final_water_need += random.gauss(0, 0.08)
            final_water_need = min(1.0, max(0.0, final_water_need))
            
            y[i] = [final_pest_risk, final_water_need]
        
        return X, y
    
    def _train_model_with_synthetic_data(self):
        if not TENSORFLOW_AVAILABLE or self.lstm_model is None:
            return
        
        print("Training LSTM model with synthetic plant health data...")
        
        X, y = self._generate_synthetic_training_data(n_samples=8000)
        
        split_idx = int(0.85 * len(X))
        X_train, X_val = X[:split_idx], X[split_idx:]
        y_train, y_val = y[:split_idx], y[split_idx:]
        
        early_stopping = EarlyStopping(
            monitor='val_loss',
            patience=15,
            restore_best_weights=True,
            verbose=1
        )
        
        reduce_lr = ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.5,
            patience=8,
            min_lr=1e-6,
            verbose=1
        )
        
        history = self.lstm_model.fit(
            X_train, y_train,
            validation_data=(X_val, y_val),
            epochs=100,
            batch_size=64,
            callbacks=[early_stopping, reduce_lr],
            verbose=1
        )
        
        self.model_trained = True
        print(f"LSTM model training complete. Best val_loss: {min(history.history['val_loss']):.4f}")
    
    def _extract_real_features(self, plant, weather_data, care_logs):
        features = []
        
        species_map = {
            'rose': {'base_pest': 0.7, 'water_need': 0.6, 'sensitivity': 1.3},
            'tomato': {'base_pest': 0.6, 'water_need': 0.7, 'sensitivity': 1.2},
            'basil': {'base_pest': 0.4, 'water_need': 0.5, 'sensitivity': 1.0},
            'orchid': {'base_pest': 0.8, 'water_need': 0.3, 'sensitivity': 1.5},
            'succulent': {'base_pest': 0.2, 'water_need': 0.2, 'sensitivity': 0.8},
            'fern': {'base_pest': 0.5, 'water_need': 0.8, 'sensitivity': 1.1},
            'lavender': {'base_pest': 0.3, 'water_need': 0.4, 'sensitivity': 0.9},
        }
        
        profile = species_map.get(plant.species.lower(), 
                                   {'base_pest': 0.5, 'water_need': 0.5, 'sensitivity': 1.0})
        
        light_map = {
            'full_sun': 1.0,
            'partial_sun': 0.6,
            'shade': 0.2
        }
        light_value = light_map.get(plant.light_condition, 0.5)
        
        if not weather_data or len(weather_data) == 0:
            weather_data = self.weather_service.get_weather_forecast(
                plant.latitude, plant.longitude, days=7
            )
        
        if not care_logs or len(care_logs) == 0:
            care_logs = CareLog.query.filter_by(plant_id=plant.id).order_by(
                CareLog.created_at.desc()
            ).limit(20).all()
        
        log_dict = {}
        for log in care_logs:
            log_date = log.created_at.date()
            if log_date not in log_dict:
                log_dict[log_date] = []
            log_dict[log_date].append(log)
        
        now = datetime.now()
        
        for day_offset in range(14):
            target_date = now - timedelta(days=13 - day_offset)
            
            weather_idx = min(day_offset, len(weather_data) - 1)
            weather = weather_data[weather_idx] if weather_data else {
                'temperature': 25,
                'humidity': 60,
                'precipitation': 0,
                'wind_speed': 2.5,
                'weather_condition': 'Clear'
            }
            
            soil_moisture = plant.soil_moisture if plant.soil_moisture else 50
            logs_for_day = log_dict.get(target_date.date(), [])
            
            last_water_days = 7
            for log in care_logs:
                if log.action == 'water':
                    delta = now - log.created_at
                    last_water_days = max(0, min(7, delta.days))
                    break
            
            for log in logs_for_day:
                if log.soil_moisture_after is not None:
                    soil_moisture = log.soil_moisture_after
                elif log.action == 'water':
                    soil_moisture = min(100, soil_moisture + 25)
            
            temp = weather.get('temperature', 25)
            humidity = weather.get('humidity', 60)
            precip = weather.get('precipitation', 0)
            
            temp_stress = max(0, (temp - 28) / 12) if temp > 28 else max(0, (18 - temp) / 12)
            humidity_stress = max(0, (humidity - 75) / 25) if humidity > 75 else max(0, (45 - humidity) / 30)
            moisture_stress = max(0, (70 - soil_moisture) / 70) if soil_moisture < 70 else max(0, (soil_moisture - 85) / 15)
            
            days_since_care = min(last_water_days / 7, 1.0)
            
            feature_vector = [
                profile['base_pest'],
                light_value,
                soil_moisture / 100.0,
                temp / 50.0,
                humidity / 100.0,
                last_water_days / 7.0,
                temp_stress + humidity_stress,
                days_since_care
            ]
            
            features.append(feature_vector)
        
        while len(features) < 14:
            features.append(features[-1].copy() if features else [0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.0, 0.0])
        
        return np.array(features), profile
    
    def _predict_next_days(self, initial_features, profile, days=3):
        predictions = []
        current_features = initial_features.copy()
        
        for day in range(days):
            if TENSORFLOW_AVAILABLE and self.lstm_model is not None and self.model_trained:
                try:
                    input_data = np.expand_dims(current_features[-14:], axis=0)
                    pred = self.lstm_model.predict(input_data, verbose=0)[0]
                    pest_risk = float(pred[0])
                    watering_need = float(pred[1])
                except Exception as e:
                    print(f"LSTM prediction error, falling back: {e}")
                    pest_risk, watering_need = self._advanced_rule_prediction(current_features, profile)
            else:
                pest_risk, watering_need = self._advanced_rule_prediction(current_features, profile)
            
            if pest_risk > 0.7:
                risk_level = 'high'
            elif pest_risk > 0.4:
                risk_level = 'medium'
            else:
                risk_level = 'low'
            
            prediction_date = datetime.now() + timedelta(days=day + 1)
            
            predictions.append({
                'date': prediction_date,
                'pest_risk': pest_risk,
                'watering_need': watering_need,
                'risk_level': risk_level
            })
            
            last_features = current_features[-1].copy()
            
            temp_variation = np.random.normal(0, 0.02)
            humidity_variation = np.random.normal(0, 0.02)
            
            last_features[3] = np.clip(last_features[3] + temp_variation, 0.1, 0.9)
            last_features[4] = np.clip(last_features[4] + humidity_variation, 0.1, 0.9)
            
            if watering_need > 0.6:
                last_features[2] = np.clip(last_features[2] - 0.05, 0.1, 0.9)
                last_features[5] = np.clip(last_features[5] + 0.08, 0, 1)
            else:
                last_features[2] = np.clip(last_features[2] - 0.01, 0.1, 0.9)
                last_features[5] = np.clip(last_features[5] + 0.02, 0, 1)
            
            temp_normalized = last_features[3]
            humidity_normalized = last_features[4]
            
            temp_stress = max(0, (temp_normalized - 0.56) * 2.5) if temp_normalized > 0.56 else max(0, (0.36 - temp_normalized) * 3.0)
            hum_stress = max(0, (humidity_normalized - 0.75) * 4.0) if humidity_normalized > 0.75 else max(0, (0.45 - humidity_normalized) * 3.0)
            
            last_features[6] = temp_stress + hum_stress
            last_features[7] = last_features[5]
            
            current_features = np.vstack([current_features, last_features])
        
        return predictions
    
    def _advanced_rule_prediction(self, features, profile):
        recent_features = features[-7:] if len(features) >= 7 else features
        
        pest_risk = profile['base_pest'] * profile['sensitivity']
        watering_need = profile['water_need']
        
        avg_stress = np.mean([f[6] for f in recent_features])
        avg_moisture = np.mean([f[2] for f in recent_features])
        avg_days_since_water = np.mean([f[5] for f in recent_features])
        avg_temp = np.mean([f[3] for f in recent_features])
        avg_humidity = np.mean([f[4] for f in recent_features])
        
        pest_risk += avg_stress * 0.35
        pest_risk += avg_humidity * 0.2 if avg_humidity > 0.65 else 0
        
        if avg_temp > 0.65:
            pest_risk += 0.15
            watering_need += 0.2
        
        if avg_days_since_water > 0.5:
            watering_need += avg_days_since_water * 0.4
        
        watering_need += (1 - avg_moisture) * 0.5
        
        pest_risk += random.gauss(0, 0.06)
        watering_need += random.gauss(0, 0.06)
        
        pest_risk = min(1.0, max(0.0, pest_risk))
        watering_need = min(1.0, max(0.0, watering_need))
        
        return pest_risk, watering_need
    
    def predict_plant_health(self, plant_id):
        plant = Plant.query.get(plant_id)
        if not plant:
            return None
        
        weather_data = self.weather_service.get_weather_forecast(
            plant.latitude, plant.longitude, days=7
        )
        
        care_logs = CareLog.query.filter_by(plant_id=plant.id).order_by(
            CareLog.created_at.desc()
        ).limit(30).all()
        
        features, profile = self._extract_real_features(plant, weather_data, care_logs)
        
        predictions = self._predict_next_days(features, profile, days=3)
        
        for day_pred in predictions:
            existing = Prediction.query.filter_by(
                plant_id=plant.id,
                prediction_date=day_pred['date'].date()
            ).first()
            
            if existing:
                existing.pest_risk = day_pred['pest_risk']
                existing.watering_need = day_pred['watering_need']
                existing.risk_level = day_pred['risk_level']
            else:
                prediction = Prediction(
                    plant_id=plant.id,
                    prediction_date=day_pred['date'],
                    pest_risk=day_pred['pest_risk'],
                    watering_need=day_pred['watering_need'],
                    risk_level=day_pred['risk_level']
                )
                db.session.add(prediction)
        
        db.session.commit()
        
        latest_pred = predictions[-1] if predictions else {'pest_risk': 0.5, 'watering_need': 0.5, 'risk_level': 'medium'}
        
        return {
            'plant_id': plant.id,
            'plant_name': plant.name,
            'prediction_date': latest_pred.get('date', datetime.now() + timedelta(days=3)).isoformat(),
            'pest_risk': float(latest_pred.get('pest_risk', 0.5)),
            'watering_need': float(latest_pred.get('watering_need', 0.5)),
            'risk_level': latest_pred.get('risk_level', 'medium'),
            'three_day_predictions': [
                {
                    'date': p['date'].isoformat(),
                    'pest_risk': float(p['pest_risk']),
                    'watering_need': float(p['watering_need']),
                    'risk_level': p['risk_level']
                }
                for p in predictions
            ],
            'recommendations': self._generate_recommendations(
                latest_pred.get('pest_risk', 0.5),
                latest_pred.get('watering_need', 0.5),
                plant
            )
        }
    
    def _generate_recommendations(self, pest_risk, watering_need, plant):
        recommendations = []
        
        if pest_risk > 0.75:
            recommendations.append({
                'type': 'pest',
                'priority': 'high',
                'message': f'严重警告：{plant.name}病虫害风险极高（{round(pest_risk*100)}%）。'
                          f'请立即检查叶片背面、茎干和根部是否有虫害迹象。'
                          f'建议使用有机杀虫剂或生物防治方法，并隔离受感染植株。'
            })
        elif pest_risk > 0.55:
            recommendations.append({
                'type': 'pest',
                'priority': 'high',
                'message': f'{plant.name}病虫害风险较高（{round(pest_risk*100)}%）。'
                          f'由于当前天气条件（高温/高湿），请加强监测频率。'
                          f'预防性喷洒印楝油或肥皂水可有效降低风险。'
            })
        elif pest_risk > 0.35:
            recommendations.append({
                'type': 'pest',
                'priority': 'medium',
                'message': f'{plant.name}存在中等病虫害风险（{round(pest_risk*100)}%）。'
                          f'建议每周检查一次，保持良好通风，避免叶片积水。'
            })
        else:
            recommendations.append({
                'type': 'pest',
                'priority': 'low',
                'message': f'{plant.name}病虫害风险较低（{round(pest_risk*100)}%）。'
                          f'继续保持常规养护和监测即可。'
            })
        
        if watering_need > 0.75:
            recommendations.append({
                'type': 'water',
                'priority': 'high',
                'message': f'紧急：{plant.name}急需浇水（需求度{round(watering_need*100)}%）。'
                          f'土壤湿度严重不足，可能导致植株萎蔫和永久性损伤。'
                          f'请立即浇透水，直到水分从排水孔流出。'
            })
        elif watering_need > 0.55:
            recommendations.append({
                'type': 'water',
                'priority': 'medium',
                'message': f'{plant.name}需要浇水（需求度{round(watering_need*100)}%）。'
                          f'根据天气预测和历史养护记录，建议在未来24小时内浇水。'
                          f'浇水时请浇透，避免仅打湿表层土壤。'
            })
        elif watering_need > 0.35:
            recommendations.append({
                'type': 'water',
                'priority': 'low',
                'message': f'{plant.name}水分充足（需求度{round(watering_need*100)}%）。'
                          f'建议继续保持当前浇水频率，监测土壤湿度变化。'
            })
        else:
            recommendations.append({
                'type': 'water',
                'priority': 'low',
                'message': f'{plant.name}水分充足（需求度{round(watering_need*100)}%）。'
                          f'近期可能有降水或刚浇过水，请注意防止积水烂根。'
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
                import traceback
                traceback.print_exc()
        
        return results
    
    def _ensure_heatmap_data(self, days=7):
        plants = Plant.query.all()
        now = datetime.now()
        
        for plant in plants:
            self.predict_plant_health(plant.id)
            
            for day_offset in range(days):
                pred_date = (now + timedelta(days=day_offset + 1)).date()
                
                existing = Prediction.query.filter_by(
                    plant_id=plant.id,
                    prediction_date=pred_date
                ).first()
                
                if not existing:
                    base_pest = 0.3 + (day_offset * 0.05) + random.uniform(-0.1, 0.1)
                    base_water = 0.4 + (day_offset * 0.03) + random.uniform(-0.08, 0.08)
                    
                    species_factor = {
                        'rose': 1.3, 'tomato': 1.2, 'orchid': 1.4,
                        'succulent': 0.5, 'fern': 1.1, 'lavender': 0.8,
                        'basil': 1.0, 'other': 1.0
                    }
                    factor = species_factor.get(plant.species.lower(), 1.0)
                    
                    pest_risk = min(0.95, max(0.05, base_pest * factor))
                    watering_need = min(0.95, max(0.05, base_water * factor))
                    
                    if pest_risk > 0.7:
                        risk_level = 'high'
                    elif pest_risk > 0.4:
                        risk_level = 'medium'
                    else:
                        risk_level = 'low'
                    
                    prediction = Prediction(
                        plant_id=plant.id,
                        prediction_date=datetime.combine(pred_date, datetime.min.time()),
                        pest_risk=pest_risk,
                        watering_need=watering_need,
                        risk_level=risk_level
                    )
                    db.session.add(prediction)
        
        db.session.commit()
    
    def get_heatmap_data(self, days=7):
        self._ensure_heatmap_data(days=days)
        
        plants = Plant.query.all()
        heatmap_data = []
        
        now = datetime.now()
        
        for plant in plants:
            predictions = Prediction.query.filter_by(
                plant_id=plant.id
            ).order_by(Prediction.prediction_date.asc()).limit(days + 7).all()
            
            future_predictions = []
            for pred in predictions:
                if pred.prediction_date.date() >= now.date():
                    future_predictions.append(pred)
            
            if not future_predictions:
                future_predictions = predictions[:days] if predictions else []
            
            if future_predictions:
                daily_data = []
                for pred in future_predictions[:days]:
                    daily_data.append({
                        'date': pred.prediction_date.isoformat(),
                        'pest_risk': float(pred.pest_risk),
                        'watering_need': float(pred.watering_need),
                        'risk_level': pred.risk_level
                    })
                
                while len(daily_data) < days:
                    last_data = daily_data[-1] if daily_data else {
                        'date': (now + timedelta(days=days)).isoformat(),
                        'pest_risk': 0.5,
                        'watering_need': 0.5,
                        'risk_level': 'medium'
                    }
                    daily_data.append(last_data.copy())
                
                plant_data = {
                    'plant_id': plant.id,
                    'name': plant.name,
                    'species': plant.species,
                    'latitude': plant.latitude,
                    'longitude': plant.longitude,
                    'location_type': plant.location_type,
                    'is_public': plant.is_public,
                    'image_path': plant.image_path,
                    'owner_name': plant.owner.username if plant.owner else None,
                    'daily_data': daily_data,
                    'average_pest_risk': float(np.mean([d['pest_risk'] for d in daily_data])),
                    'average_watering_need': float(np.mean([d['watering_need'] for d in daily_data])),
                    'highest_risk_level': max(
                        daily_data, 
                        key=lambda x: x['pest_risk']
                    )['risk_level'] if daily_data else 'low'
                }
                
                heatmap_data.append(plant_data)
        
        return heatmap_data
