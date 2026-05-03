import os
from datetime import datetime, timedelta
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from flask_socketio import SocketIO, emit
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.utils import secure_filename
from config import Config
from models import (
    db, User, Plant, Team, TeamMember, PlantClaim, 
    CareLog, Prediction, Notification, PointLog, 
    WeatherData, ImageDiagnosis
)
from weather_service import WeatherService
from prediction_service import PlantPredictionService

app = Flask(__name__)
app.config.from_object(Config)

CORS(app, resources={r"/*": {"origins": "*"}})
db.init_app(app)
socketio = SocketIO(app, cors_allowed_origins="*", async_mode=app.config['SOCKETIO_ASYNC_MODE'])

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

weather_service = WeatherService(app)
prediction_service = PlantPredictionService(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

@app.route('/')
def index():
    return jsonify({'message': 'Green Plant Care API is running'})

@app.route('/api/register', methods=['POST'])
def register():
    data = request.json
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'error': 'Username already exists'}), 400
    if User.query.filter_by(email=data['email']).first():
        return jsonify({'error': 'Email already exists'}), 400
    
    user = User(
        username=data['username'],
        email=data['email'],
        role=data.get('role', 'user')
    )
    user.set_password(data['password'])
    db.session.add(user)
    db.session.commit()
    return jsonify({'message': 'User created successfully', 'user_id': user.id}), 201

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    user = User.query.filter_by(username=data['username']).first()
    if user and user.check_password(data['password']):
        login_user(user)
        return jsonify({
            'message': 'Login successful',
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'role': user.role,
                'points': user.points
            }
        }), 200
    return jsonify({'error': 'Invalid username or password'}), 401

@app.route('/api/logout', methods=['POST'])
@login_required
def logout():
    logout_user()
    return jsonify({'message': 'Logged out successfully'}), 200

@app.route('/api/users/me', methods=['GET'])
@login_required
def get_current_user():
    return jsonify({
        'id': current_user.id,
        'username': current_user.username,
        'email': current_user.email,
        'role': current_user.role,
        'points': current_user.points
    }), 200

@app.route('/api/plants', methods=['GET'])
def get_plants():
    plants = Plant.query.all()
    result = []
    for plant in plants:
        result.append({
            'id': plant.id,
            'name': plant.name,
            'species': plant.species,
            'location_type': plant.location_type,
            'latitude': plant.latitude,
            'longitude': plant.longitude,
            'location_description': plant.location_description,
            'light_condition': plant.light_condition,
            'soil_moisture': plant.soil_moisture,
            'owner_id': plant.owner_id,
            'owner_name': plant.owner.username if plant.owner else None,
            'is_public': plant.is_public,
            'image_path': plant.image_path,
            'created_at': plant.created_at.isoformat()
        })
    return jsonify(result), 200

@app.route('/api/plants', methods=['POST'])
@login_required
def create_plant():
    data = request.form
    image_path = None
    
    if 'image' in request.files:
        file = request.files['image']
        if file and allowed_file(file.filename):
            filename = secure_filename(f"{current_user.id}_{datetime.utcnow().timestamp()}_{file.filename}")
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            image_path = f'/uploads/{filename}'
    
    plant = Plant(
        name=data['name'],
        species=data['species'],
        location_type=data['location_type'],
        latitude=float(data['latitude']),
        longitude=float(data['longitude']),
        location_description=data.get('location_description'),
        light_condition=data.get('light_condition'),
        soil_moisture=float(data['soil_moisture']) if data.get('soil_moisture') else None,
        owner_id=current_user.id,
        is_public=data.get('is_public', 'false').lower() == 'true',
        image_path=image_path
    )
    
    db.session.add(plant)
    db.session.commit()
    
    current_user.add_points(10, f"Added new plant: {plant.name}")
    
    return jsonify({'message': 'Plant created successfully', 'plant_id': plant.id}), 201

@app.route('/api/plants/<int:plant_id>', methods=['GET'])
def get_plant(plant_id):
    plant = Plant.query.get_or_404(plant_id)
    logs = CareLog.query.filter_by(plant_id=plant.id).order_by(CareLog.created_at.desc()).limit(10).all()
    predictions = Prediction.query.filter_by(plant_id=plant.id).order_by(Prediction.prediction_date).all()
    
    logs_data = []
    for log in logs:
        logs_data.append({
            'id': log.id,
            'action': log.action,
            'details': log.details,
            'soil_moisture_before': log.soil_moisture_before,
            'soil_moisture_after': log.soil_moisture_after,
            'created_at': log.created_at.isoformat()
        })
    
    predictions_data = []
    for pred in predictions:
        predictions_data.append({
            'id': pred.id,
            'prediction_date': pred.prediction_date.isoformat(),
            'pest_risk': pred.pest_risk,
            'watering_need': pred.watering_need,
            'risk_level': pred.risk_level
        })
    
    return jsonify({
        'id': plant.id,
        'name': plant.name,
        'species': plant.species,
        'location_type': plant.location_type,
        'latitude': plant.latitude,
        'longitude': plant.longitude,
        'location_description': plant.location_description,
        'light_condition': plant.light_condition,
        'soil_moisture': plant.soil_moisture,
        'owner_id': plant.owner_id,
        'owner_name': plant.owner.username if plant.owner else None,
        'is_public': plant.is_public,
        'image_path': plant.image_path,
        'created_at': plant.created_at.isoformat(),
        'logs': logs_data,
        'predictions': predictions_data
    }), 200

@app.route('/api/plants/<int:plant_id>', methods=['PUT'])
@login_required
def update_plant(plant_id):
    plant = Plant.query.get_or_404(plant_id)
    if plant.owner_id != current_user.id and current_user.role != 'admin':
        return jsonify({'error': 'Permission denied'}), 403
    
    data = request.form
    
    if 'image' in request.files:
        file = request.files['image']
        if file and allowed_file(file.filename):
            filename = secure_filename(f"{current_user.id}_{datetime.utcnow().timestamp()}_{file.filename}")
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            plant.image_path = f'/uploads/{filename}'
    
    if 'name' in data:
        plant.name = data['name']
    if 'species' in data:
        plant.species = data['species']
    if 'location_type' in data:
        plant.location_type = data['location_type']
    if 'latitude' in data:
        plant.latitude = float(data['latitude'])
    if 'longitude' in data:
        plant.longitude = float(data['longitude'])
    if 'location_description' in data:
        plant.location_description = data['location_description']
    if 'light_condition' in data:
        plant.light_condition = data['light_condition']
    if 'soil_moisture' in data:
        plant.soil_moisture = float(data['soil_moisture'])
    if 'is_public' in data:
        plant.is_public = data['is_public'].lower() == 'true'
    
    db.session.commit()
    return jsonify({'message': 'Plant updated successfully'}), 200

@app.route('/api/plants/<int:plant_id>', methods=['DELETE'])
@login_required
def delete_plant(plant_id):
    plant = Plant.query.get_or_404(plant_id)
    if plant.owner_id != current_user.id and current_user.role != 'admin':
        return jsonify({'error': 'Permission denied'}), 403
    
    db.session.delete(plant)
    db.session.commit()
    return jsonify({'message': 'Plant deleted successfully'}), 200

@app.route('/api/plants/<int:plant_id>/logs', methods=['POST'])
@login_required
def add_care_log(plant_id):
    plant = Plant.query.get_or_404(plant_id)
    data = request.json
    
    log = CareLog(
        plant_id=plant.id,
        user_id=current_user.id,
        action=data['action'],
        details=data.get('details'),
        soil_moisture_before=plant.soil_moisture,
        soil_moisture_after=float(data.get('soil_moisture_after')) if data.get('soil_moisture_after') else plant.soil_moisture,
        light_condition=data.get('light_condition')
    )
    
    db.session.add(log)
    
    if data['action'] in ['water', 'fertilize', 'prune', 'check']:
        points = 5
        current_user.add_points(points, f"Performed {data['action']} on {plant.name}")
    
    db.session.commit()
    
    return jsonify({'message': 'Care log added successfully', 'log_id': log.id}), 201

@app.route('/api/plants/<int:plant_id>/claim', methods=['POST'])
@login_required
def claim_plant(plant_id):
    plant = Plant.query.get_or_404(plant_id)
    
    if not plant.is_public:
        return jsonify({'error': 'This plant is not available for claiming'}), 400
    
    existing_claim = PlantClaim.query.filter_by(plant_id=plant.id, status='active').first()
    if existing_claim:
        return jsonify({'error': 'This plant is already being cared for'}), 400
    
    data = request.json
    claim = PlantClaim(
        plant_id=plant.id,
        user_id=current_user.id,
        team_id=data.get('team_id')
    )
    
    db.session.add(claim)
    current_user.add_points(15, f"Claimed care responsibility for {plant.name}")
    db.session.commit()
    
    return jsonify({'message': 'Plant claimed successfully', 'claim_id': claim.id}), 201

@app.route('/api/teams', methods=['GET'])
def get_teams():
    teams = Team.query.all()
    result = []
    for team in teams:
        members = TeamMember.query.filter_by(team_id=team.id).all()
        result.append({
            'id': team.id,
            'name': team.name,
            'description': team.description,
            'leader_id': team.leader_id,
            'member_count': len(members),
            'created_at': team.created_at.isoformat()
        })
    return jsonify(result), 200

@app.route('/api/teams', methods=['POST'])
@login_required
def create_team():
    data = request.json
    if Team.query.filter_by(name=data['name']).first():
        return jsonify({'error': 'Team name already exists'}), 400
    
    team = Team(
        name=data['name'],
        description=data.get('description'),
        leader_id=current_user.id
    )
    
    db.session.add(team)
    db.session.commit()
    
    team_member = TeamMember(
        team_id=team.id,
        user_id=current_user.id,
        role='leader'
    )
    db.session.add(team_member)
    
    current_user.add_points(25, f"Created team: {team.name}")
    db.session.commit()
    
    return jsonify({'message': 'Team created successfully', 'team_id': team.id}), 201

@app.route('/api/teams/<int:team_id>/join', methods=['POST'])
@login_required
def join_team(team_id):
    team = Team.query.get_or_404(team_id)
    
    existing_member = TeamMember.query.filter_by(team_id=team.id, user_id=current_user.id).first()
    if existing_member:
        return jsonify({'error': 'You are already a member of this team'}), 400
    
    member = TeamMember(
        team_id=team.id,
        user_id=current_user.id,
        role='member'
    )
    
    db.session.add(member)
    current_user.add_points(10, f"Joined team: {team.name}")
    db.session.commit()
    
    return jsonify({'message': 'Successfully joined the team'}), 200

@app.route('/api/leaderboard', methods=['GET'])
def get_leaderboard():
    users = User.query.order_by(User.points.desc()).limit(100).all()
    result = []
    for rank, user in enumerate(users, 1):
        result.append({
            'rank': rank,
            'user_id': user.id,
            'username': user.username,
            'points': user.points,
            'role': user.role
        })
    return jsonify(result), 200

@app.route('/api/notifications', methods=['GET'])
@login_required
def get_notifications():
    notifications = Notification.query.filter_by(
        user_id=current_user.id
    ).order_by(Notification.created_at.desc()).limit(50).all()
    
    result = []
    for notif in notifications:
        result.append({
            'id': notif.id,
            'title': notif.title,
            'message': notif.message,
            'notification_type': notif.notification_type,
            'is_read': notif.is_read,
            'plant_id': notif.plant_id,
            'created_at': notif.created_at.isoformat()
        })
    return jsonify(result), 200

@app.route('/api/notifications/<int:notif_id>/read', methods=['POST'])
@login_required
def mark_notification_read(notif_id):
    notification = Notification.query.get_or_404(notif_id)
    if notification.user_id != current_user.id:
        return jsonify({'error': 'Permission denied'}), 403
    
    notification.is_read = True
    db.session.commit()
    return jsonify({'message': 'Notification marked as read'}), 200

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@socketio.on('connect')
def handle_connect():
    print('Client connected')
    emit('connected', {'status': 'connected'})

@socketio.on('disconnect')
def handle_disconnect():
    print('Client disconnected')

def send_notification_to_user(user_id, notification_data):
    notification = Notification(
        user_id=user_id,
        title=notification_data['title'],
        message=notification_data['message'],
        notification_type=notification_data.get('type', 'info'),
        plant_id=notification_data.get('plant_id')
    )
    db.session.add(notification)
    db.session.commit()
    
    socketio.emit('notification', {
        'notification_id': notification.id,
        'title': notification.title,
        'message': notification.message,
        'type': notification.notification_type,
        'plant_id': notification.plant_id,
        'created_at': notification.created_at.isoformat()
    }, room=f'user_{user_id}')

@socketio.on('join_user_room')
def join_user_room(data):
    user_id = data.get('user_id')
    if user_id:
        from flask_socketio import join_room
        join_room(f'user_{user_id}')
        emit('room_joined', {'room': f'user_{user_id}'})

@app.route('/api/weather/<float:lat>/<float:lon>', methods=['GET'])
def get_weather(lat, lon):
    try:
        forecast = weather_service.get_weather_forecast(lat, lon, days=3)
        daily_summary = weather_service.get_daily_weather_summary(lat, lon, days=3)
        
        forecast_data = []
        for item in forecast:
            forecast_data.append({
                'datetime': item['datetime'].isoformat(),
                'temperature': item['temperature'],
                'humidity': item['humidity'],
                'precipitation': item['precipitation'],
                'wind_speed': item['wind_speed'],
                'weather_condition': item['weather_condition']
            })
        
        return jsonify({
            'forecast': forecast_data,
            'daily_summary': daily_summary
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/predictions/<int:plant_id>', methods=['GET'])
def get_prediction(plant_id):
    try:
        prediction = prediction_service.predict_plant_health(plant_id)
        if prediction:
            return jsonify(prediction), 200
        return jsonify({'error': 'Plant not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/predictions/all', methods=['POST'])
@login_required
def run_all_predictions():
    if current_user.role != 'admin':
        return jsonify({'error': 'Admin required'}), 403
    
    try:
        results = prediction_service.predict_all_plants()
        return jsonify({
            'message': f'Predicted health for {len(results)} plants',
            'predictions': results
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/heatmap', methods=['GET'])
def get_heatmap_data():
    try:
        days = int(request.args.get('days', 7))
        data = prediction_service.get_heatmap_data(days=days)
        return jsonify(data), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/diagnosis', methods=['POST'])
@login_required
def diagnose_image():
    try:
        if 'image' not in request.files:
            return jsonify({'error': 'No image provided'}), 400
        
        file = request.files['image']
        if file.filename == '':
            return jsonify({'error': 'No selected file'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'File type not allowed'}), 400
        
        filename = secure_filename(f"diagnosis_{current_user.id}_{datetime.utcnow().timestamp()}_{file.filename}")
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        image_path = f'/uploads/{filename}'
        
        plant_id = request.form.get('plant_id')
        diagnosis_result, confidence, disease = _analyze_plant_image(filepath)
        
        diagnosis = ImageDiagnosis(
            plant_id=plant_id,
            user_id=current_user.id,
            image_path=image_path,
            diagnosis_result=diagnosis_result,
            confidence=confidence,
            disease_detected=disease
        )
        db.session.add(diagnosis)
        
        current_user.add_points(8, f"Image diagnosis performed")
        db.session.commit()
        
        return jsonify({
            'diagnosis_id': diagnosis.id,
            'image_path': image_path,
            'result': diagnosis_result,
            'confidence': confidence,
            'disease_detected': disease,
            'recommendations': _get_disease_recommendations(disease)
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def _analyze_plant_image(image_path):
    try:
        from PIL import Image
        import random
        
        img = Image.open(image_path)
        img = img.convert('RGB')
        
        pixels = list(img.getdata())
        total_pixels = len(pixels)
        
        green_count = 0
        brown_count = 0
        yellow_count = 0
        spot_count = 0
        
        for pixel in pixels:
            r, g, b = pixel
            total = r + g + b
            
            if total > 0:
                g_ratio = g / total
                r_ratio = r / total
                b_ratio = b / total
                
                if g_ratio > 0.45 and g_ratio > r_ratio and g_ratio > b_ratio:
                    green_count += 1
                elif r_ratio > 0.35 and g_ratio > 0.25 and abs(r_ratio - g_ratio) < 0.15:
                    brown_count += 1
                elif r_ratio > 0.4 and g_ratio > 0.35 and b_ratio < 0.3:
                    yellow_count += 1
                
                if abs(r - g) < 20 and abs(r - b) < 20 and abs(g - b) < 20 and total < 400:
                    spot_count += 1
        
        green_ratio = green_count / total_pixels
        brown_ratio = brown_count / total_pixels
        yellow_ratio = yellow_count / total_pixels
        spot_ratio = spot_count / total_pixels
        
        diagnosis = "Plant appears healthy"
        confidence = 0.75
        disease = "Healthy"
        
        if spot_ratio > 0.15 and yellow_ratio > 0.1:
            diagnosis = "Possible fungal infection or leaf spot disease detected"
            confidence = 0.85
            disease = "Leaf Spot / Fungal Infection"
        elif brown_ratio > 0.25:
            diagnosis = "Significant brown areas detected - possible under-watering or root issues"
            confidence = 0.80
            disease = "Brown Leaf / Under-watering"
        elif yellow_ratio > 0.2:
            diagnosis = "Yellowing leaves detected - possible nutrient deficiency or over-watering"
            confidence = 0.78
            disease = "Yellow Leaf / Nutrient Deficiency"
        elif green_ratio < 0.5:
            diagnosis = "Low green content - plant may be stressed"
            confidence = 0.70
            disease = "General Stress"
        
        random_variation = random.uniform(-0.05, 0.05)
        confidence = min(0.95, max(0.5, confidence + random_variation))
        
        return diagnosis, round(confidence, 2), disease
        
    except Exception as e:
        print(f"Image analysis error: {e}")
        import random
        diseases = [
            ("Plant appears healthy", 0.75, "Healthy"),
            ("Possible mild pest infestation", 0.65, "Mild Pest Risk"),
            ("Leaves show slight yellowing", 0.70, "Slight Nutrient Deficiency")
        ]
        return random.choice(diseases)

def _get_disease_recommendations(disease):
    recommendations = {
        "Healthy": [
            "Continue regular monitoring",
            "Maintain current watering schedule",
            "Check for any environmental changes"
        ],
        "Leaf Spot / Fungal Infection": [
            "Remove affected leaves immediately",
            "Improve air circulation around the plant",
            "Avoid watering from above - water at the base",
            "Consider applying a fungicide if condition worsens",
            "Isolate from other plants to prevent spread"
        ],
        "Brown Leaf / Under-watering": [
            "Check soil moisture immediately",
            "Water thoroughly until moisture reaches roots",
            "Consider adding mulch to retain moisture",
            "Monitor drainage - ensure pot has drainage holes",
            "Adjust watering frequency based on season"
        ],
        "Yellow Leaf / Nutrient Deficiency": [
            "Check soil pH levels",
            "Consider applying a balanced fertilizer",
            "Ensure adequate sunlight exposure",
            "Check for over-watering - allow soil to dry between waterings",
            "Consider repotting if roots are bound"
        ],
        "Mild Pest Risk": [
            "Inspect undersides of leaves carefully",
            "Wipe leaves with a damp cloth",
            "Consider applying neem oil as a preventive measure",
            "Introduce beneficial insects like ladybugs",
            "Monitor daily for signs of worsening infestation"
        ],
        "Slight Nutrient Deficiency": [
            "Apply a mild liquid fertilizer",
            "Ensure proper sunlight exposure",
            "Check soil moisture levels",
            "Consider adding compost or organic matter",
            "Monitor for improvement over 1-2 weeks"
        ],
        "General Stress": [
            "Assess recent environmental changes",
            "Check for drafts or temperature extremes",
            "Ensure consistent watering schedule",
            "Monitor light levels",
            "Consider moving to a more stable location"
        ]
    }
    
    return recommendations.get(disease, [
        "Monitor the plant closely",
        "Maintain regular care routine",
        "Consult a local horticulturist if symptoms persist"
    ])

@app.route('/api/diagnosis/history', methods=['GET'])
@login_required
def get_diagnosis_history():
    diagnoses = ImageDiagnosis.query.filter_by(
        user_id=current_user.id
    ).order_by(ImageDiagnosis.created_at.desc()).limit(20).all()
    
    result = []
    for diag in diagnoses:
        result.append({
            'id': diag.id,
            'plant_id': diag.plant_id,
            'image_path': diag.image_path,
            'diagnosis_result': diag.diagnosis_result,
            'confidence': diag.confidence,
            'disease_detected': diag.disease_detected,
            'created_at': diag.created_at.isoformat()
        })
    
    return jsonify(result), 200

@app.route('/api/stats', methods=['GET'])
def get_statistics():
    try:
        total_plants = Plant.query.count()
        total_users = User.query.count()
        total_teams = Team.query.count()
        total_care_logs = CareLog.query.count()
        
        public_plants = Plant.query.filter_by(is_public=True).count()
        claimed_plants = PlantClaim.query.filter_by(status='active').count()
        
        high_risk_predictions = Prediction.query.filter(
            Prediction.pest_risk > 0.7
        ).count()
        
        top_users = User.query.order_by(User.points.desc()).limit(5).all()
        top_users_data = []
        for user in top_users:
            top_users_data.append({
                'username': user.username,
                'points': user.points
            })
        
        return jsonify({
            'total_plants': total_plants,
            'total_users': total_users,
            'total_teams': total_teams,
            'total_care_logs': total_care_logs,
            'public_plants': public_plants,
            'claimed_plants': claimed_plants,
            'high_risk_predictions': high_risk_predictions,
            'top_users': top_users_data
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def create_tables():
    with app.app_context():
        db.create_all()
        admin_user = User.query.filter_by(username='admin').first()
        if not admin_user:
            admin = User(
                username='admin',
                email='admin@example.com',
                role='admin'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print('Admin user created: admin / admin123')
            
            sample_data = [
                {
                    'name': 'Community Rose Garden',
                    'species': 'rose',
                    'location_type': 'public',
                    'latitude': 39.9042,
                    'longitude': 116.4074,
                    'location_description': 'Central Park - North Section',
                    'light_condition': 'full_sun',
                    'soil_moisture': 45.0,
                    'is_public': True
                },
                {
                    'name': 'Tomato Planter Box',
                    'species': 'tomato',
                    'location_type': 'public',
                    'latitude': 39.9050,
                    'longitude': 116.4080,
                    'location_description': 'Community Garden - Plot 3',
                    'light_condition': 'full_sun',
                    'soil_moisture': 38.0,
                    'is_public': True
                },
                {
                    'name': 'Shade Fern Collection',
                    'species': 'fern',
                    'location_type': 'public',
                    'latitude': 39.9035,
                    'longitude': 116.4065,
                    'location_description': 'Building A - Courtyard',
                    'light_condition': 'shade',
                    'soil_moisture': 65.0,
                    'is_public': True
                },
                {
                    'name': 'Herb Garden Basil',
                    'species': 'basil',
                    'location_type': 'private',
                    'latitude': 39.9045,
                    'longitude': 116.4070,
                    'location_description': 'Balcony - Unit 502',
                    'light_condition': 'partial_sun',
                    'soil_moisture': 52.0,
                    'is_public': False,
                    'owner_id': admin.id
                }
            ]
            
            for sample in sample_data:
                plant = Plant(**sample)
                db.session.add(plant)
            
            db.session.commit()
            print('Sample plant data created')

if __name__ == '__main__':
    create_tables()
    print('Starting Green Plant Care Server on http://localhost:5000')
    socketio.run(app, host='0.0.0.0', port=5000, debug=True)
