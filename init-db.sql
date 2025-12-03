-- Инициализация базы данных спортивных событий

CREATE TABLE IF NOT EXISTS events (
    id SERIAL PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    sport_type VARCHAR(100) NOT NULL,
    date TIMESTAMP NOT NULL,
    location VARCHAR(200) NOT NULL,
    description TEXT,
    max_participants INTEGER DEFAULT 100,
    status VARCHAR(50) DEFAULT 'planned',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS participants (
    id SERIAL PRIMARY KEY,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    phone VARCHAR(20),
    birth_date DATE,
    category VARCHAR(50),
    event_id INTEGER REFERENCES events(id) ON DELETE CASCADE,
    registration_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(50) DEFAULT 'registered'
);

CREATE TABLE IF NOT EXISTS results (
    id SERIAL PRIMARY KEY,
    participant_id INTEGER REFERENCES participants(id) ON DELETE CASCADE,
    event_id INTEGER REFERENCES events(id) ON DELETE CASCADE,
    score FLOAT,
    time_result VARCHAR(20),
    place INTEGER,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS admins (
    id SERIAL PRIMARY KEY,
    username VARCHAR(80) UNIQUE NOT NULL,
    password_hash VARCHAR(256) NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Индексы для оптимизации
CREATE INDEX IF NOT EXISTS idx_participants_event_id ON participants(event_id);
CREATE INDEX IF NOT EXISTS idx_participants_email ON participants(email);
CREATE INDEX IF NOT EXISTS idx_results_event_id ON results(event_id);
CREATE INDEX IF NOT EXISTS idx_results_participant_id ON results(participant_id);
CREATE INDEX IF NOT EXISTS idx_events_date ON events(date);

-- Тестовые данные
INSERT INTO events (name, sport_type, date, location, description, max_participants) VALUES
    ('Марафон Москвы 2025', 'Бег', '2025-12-15 08:00:00', 'Москва, парк Горького', 'Городской марафон на дистанцию 42 км', 500),
    ('Чемпионат по теннису', 'Теннис', '2025-12-20 10:00:00', 'Спортивный клуб Олимп', 'Открытый чемпионат по одиночному разряду', 32),
    ('Студенческая лига по волейболу', 'Волейбол', '2025-12-22 15:00:00', 'УСК МИРЭА', 'Чемпионат среди студенческих команд', 12);

INSERT INTO admins (username, password_hash, email) VALUES
    ('admin', 'hashed_password_here', 'admin@sports.local');
