import pytest
from app import app, db
from datetime import datetime, timedelta

@pytest.fixture
def client():
    """Создание тестового клиента"""
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
        yield client
        with app.app_context():
            db.drop_all()

def test_index_page(client):
    """Тест главной страницы"""
    response = client.get('/')
    assert response.status_code == 200

def test_events_list(client):
    """Тест страницы списка событий"""
    response = client.get('/events')
    assert response.status_code == 200

def test_api_events(client):
    """Тест API получения событий"""
    response = client.get('/api/events')
    assert response.status_code == 200
    assert response.content_type == 'application/json'

def test_api_stats(client):
    """Тест API статистики"""
    response = client.get('/api/stats')
    assert response.status_code == 200
    data = response.get_json()
    assert 'total_events' in data
    assert 'total_participants' in data

def test_create_event(client):
    """Тест создания события"""
    from app import Event
    with app.app_context():
        event_date = datetime.utcnow() + timedelta(days=7)
        event = Event(
            name='Тестовое соревнование',
            sport_type='Бег',
            date=event_date,
            location='Москва'
        )
        db.session.add(event)
        db.session.commit()
        
        assert Event.query.count() == 1
        assert Event.query.first().name == 'Тестовое соревнование'

def test_register_participant(client):
    """Тест регистрации участника"""
    from app import Event, Participant
    with app.app_context():
        event_date = datetime.utcnow() + timedelta(days=7)
        event = Event(
            name='Тестовое соревнование',
            sport_type='Бег',
            date=event_date,
            location='Москва'
        )
        db.session.add(event)
        db.session.commit()
        event_id = event.id
    
    response = client.post(f'/register/{event_id}', data={
        'first_name': 'Иван',
        'last_name': 'Иванов',
        'email': 'ivan@test.com',
        'phone': '+7 999 123 4567',
        'category': 'Любители'
    }, follow_redirects=True)
    
    assert response.status_code == 200
    
    with app.app_context():
        participant = Participant.query.filter_by(email='ivan@test.com').first()
        assert participant is not None
        assert participant.first_name == 'Иван'

def test_admin_panel(client):
    """Тест администраторской панели"""
    response = client.get('/admin')
    assert response.status_code == 200
