from flask import Flask, render_template, request, redirect, url_for, jsonify, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-2025')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get(
    'DATABASE_URL', 
    'postgresql://sports_user:sports_password@localhost:5432/sports_events'
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ==================== МОДЕЛИ ====================

class Event(db.Model):
    """Модель спортивного события"""
    __tablename__ = 'events'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    sport_type = db.Column(db.String(100), nullable=False)
    date = db.Column(db.DateTime, nullable=False)
    location = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    max_participants = db.Column(db.Integer, default=100)
    status = db.Column(db.String(50), default='planned')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    participants = db.relationship('Participant', backref='event', lazy=True, cascade='all, delete-orphan')
    results = db.relationship('Result', backref='event', lazy=True, cascade='all, delete-orphan')

class Participant(db.Model):
    """Модель участника"""
    __tablename__ = 'participants'
    
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    phone = db.Column(db.String(20))
    birth_date = db.Column(db.Date)
    category = db.Column(db.String(50))
    event_id = db.Column(db.Integer, db.ForeignKey('events.id'), nullable=False)
    registration_date = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(50), default='registered')

class Result(db.Model):
    """Модель результата участника"""
    __tablename__ = 'results'
    
    id = db.Column(db.Integer, primary_key=True)
    participant_id = db.Column(db.Integer, db.ForeignKey('participants.id'), nullable=False)
    event_id = db.Column(db.Integer, db.ForeignKey('events.id'), nullable=False)
    score = db.Column(db.Float)
    time_result = db.Column(db.String(20))
    place = db.Column(db.Integer)
    notes = db.Column(db.Text)
    
    participant = db.relationship('Participant', backref='results')

class Admin(db.Model):
    """Модель администратора"""
    __tablename__ = 'admins'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)

# ==================== МАРШРУТЫ ====================

@app.route('/')
def index():
    """Главная страница со списком событий"""
    events = Event.query.order_by(Event.date.desc()).all()
    upcoming_count = len([e for e in events if e.date > datetime.utcnow()])
    return render_template('index.html', events=events, upcoming_count=upcoming_count)

@app.route('/events')
def events_list():
    """Список всех спортивных событий"""
    events = Event.query.all()
    total_participants = sum(len(e.participants) for e in events)
    return render_template('events.html', events=events, total_participants=total_participants)

@app.route('/event/<int:event_id>')
def event_detail(event_id):
    """Детальная информация о событии"""
    event = Event.query.get_or_404(event_id)
    participants = Participant.query.filter_by(event_id=event_id).all()
    availability = event.max_participants - len(participants)
    return render_template('event_detail.html', event=event, participants=participants, availability=availability)

@app.route('/register/<int:event_id>', methods=['GET', 'POST'])
def register_participant(event_id):
    """Регистрация участника на событие"""
    event = Event.query.get_or_404(event_id)
    
    if request.method == 'POST':
        existing = Participant.query.filter_by(email=request.form['email']).first()
        if existing:
            flash('Участник с этим email уже зарегистрирован', 'error')
            return redirect(url_for('register_participant', event_id=event_id))
        
        participant = Participant(
            first_name=request.form['first_name'],
            last_name=request.form['last_name'],
            email=request.form['email'],
            phone=request.form.get('phone'),
            category=request.form.get('category', 'Любители'),
            event_id=event_id
        )
        
        db.session.add(participant)
        db.session.commit()
        
        flash(f'Участник {participant.first_name} {participant.last_name} успешно зарегистрирован!', 'success')
        return redirect(url_for('event_detail', event_id=event_id))
    
    return render_template('register.html', event=event)

@app.route('/results/<int:event_id>')
def event_results(event_id):
    """Результаты соревнования"""
    event = Event.query.get_or_404(event_id)
    results = Result.query.filter_by(event_id=event_id).order_by(Result.place).all()
    return render_template('results.html', event=event, results=results)

@app.route('/admin')
def admin_panel():
    """Администраторская панель"""
    events = Event.query.all()
    participants_count = sum(len(e.participants) for e in events)
    return render_template('admin_panel.html', events=events, participants_count=participants_count)

@app.route('/admin/event/create', methods=['GET', 'POST'])
def create_event():
    """Создание нового события"""
    if request.method == 'POST':
        event = Event(
            name=request.form['name'],
            sport_type=request.form['sport_type'],
            date=datetime.fromisoformat(request.form['date']),
            location=request.form['location'],
            description=request.form.get('description'),
            max_participants=int(request.form.get('max_participants', 100))
        )
        db.session.add(event)
        db.session.commit()
        flash(f'Событие "{event.name}" создано успешно!', 'success')
        return redirect(url_for('admin_panel'))
    
    return render_template('create_event.html')

@app.route('/admin/results/<int:event_id>', methods=['GET', 'POST'])
def add_results(event_id):
    """Добавление результатов участников"""
    event = Event.query.get_or_404(event_id)
    participants = Participant.query.filter_by(event_id=event_id).all()
    
    if request.method == 'POST':
        for participant in participants:
            place = request.form.get(f'place_{participant.id}')
            score = request.form.get(f'score_{participant.id}')
            time_result = request.form.get(f'time_{participant.id}')
            
            if place or score or time_result:
                result = Result(
                    participant_id=participant.id,
                    event_id=event_id,
                    place=int(place) if place else None,
                    score=float(score) if score else None,
                    time_result=time_result
                )
                db.session.add(result)
        
        db.session.commit()
        flash('Результаты сохранены успешно!', 'success')
        return redirect(url_for('event_results', event_id=event_id))
    
    return render_template('add_results.html', event=event, participants=participants)

# ==================== API МАРШРУТЫ ====================

@app.route('/api/events', methods=['GET'])
def api_events():
    """API для получения списка событий"""
    events = Event.query.all()
    return jsonify([{
        'id': e.id,
        'name': e.name,
        'sport_type': e.sport_type,
        'date': e.date.isoformat(),
        'location': e.location,
        'participants_count': len(e.participants),
        'max_participants': e.max_participants,
        'status': e.status
    } for e in events])

@app.route('/api/event/<int:event_id>/participants', methods=['GET'])
def api_participants(event_id):
    """API для получения списка участников события"""
    event = Event.query.get_or_404(event_id)
    participants = Participant.query.filter_by(event_id=event_id).all()
    return jsonify([{
        'id': p.id,
        'name': f"{p.first_name} {p.last_name}",
        'email': p.email,
        'category': p.category,
        'status': p.status,
        'registration_date': p.registration_date.isoformat()
    } for p in participants])

@app.route('/api/event/<int:event_id>/results', methods=['GET'])
def api_results(event_id):
    """API для получения результатов события"""
    event = Event.query.get_or_404(event_id)
    results = Result.query.filter_by(event_id=event_id).order_by(Result.place).all()
    return jsonify([{
        'participant_name': f"{r.participant.first_name} {r.participant.last_name}",
        'place': r.place,
        'score': r.score,
        'time': r.time_result
    } for r in results])

@app.route('/api/stats', methods=['GET'])
def api_stats():
    """API для получения статистики"""
    events = Event.query.all()
    total_participants = sum(len(e.participants) for e in events)
    
    return jsonify({
        'total_events': len(events),
        'total_participants': total_participants,
        'upcoming_events': len([e for e in events if e.date > datetime.utcnow()]),
        'completed_events': len([e for e in events if e.date <= datetime.utcnow()])
    })

# ==================== ОБРАБОТКА ОШИБОК ====================

@app.errorhandler(404)
def not_found(error):
    """Обработка ошибки 404"""
    return render_template('404.html'), 404

@app.errorhandler(500)
def server_error(error):
    """Обработка ошибки 500"""
    db.session.rollback()
    return render_template('500.html'), 500

# ==================== КОНТЕКСТ ====================

@app.shell_context_processor
def make_shell_context():
    return {'db': db, 'Event': Event, 'Participant': Participant, 'Result': Result}

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(host='0.0.0.0', port=5000, debug=True)
