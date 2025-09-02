import sqlite3


def init_db():
    conn = sqlite3.connect('predictions.db')
    c = conn.cursor()

    # Новая таблица пользователей
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            first_name TEXT,
            last_name TEXT,
            numerology_count INTEGER DEFAULT 0,
            astrology_count INTEGER DEFAULT 0,
            archetype_count INTEGER DEFAULT 0,
            last_activity DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Таблица для нумерологии
    c.execute('''
        CREATE TABLE IF NOT EXISTS numerology_predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            name TEXT,
            birth_date TEXT,
            birth_time TEXT,
            deepseek_response TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Таблица для астрологии
    c.execute('''
        CREATE TABLE IF NOT EXISTS astrology_predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            name TEXT,
            birth_date TEXT,
            birth_time TEXT,
            birth_city TEXT,
            birth_country TEXT,
            deepseek_response TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Таблица для архетипов
    c.execute('''
        CREATE TABLE IF NOT EXISTS archetype_predictions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            name TEXT,
            birth_date TEXT,
            birth_time TEXT,
            birth_city TEXT,
            birth_country TEXT,
            deepseek_response TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    conn.commit()
    conn.close()


def create_or_update_user(user_id, username, first_name, last_name):
    conn = sqlite3.connect('predictions.db')
    c = conn.cursor()
    c.execute('''
        INSERT INTO users (user_id, username, first_name, last_name)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(user_id) DO UPDATE SET
            username = excluded.username,
            first_name = excluded.first_name,
            last_name = excluded.last_name,
            last_activity = CURRENT_TIMESTAMP
    ''', (user_id, username, first_name, last_name))
    conn.commit()
    conn.close()


def increment_prediction_count(user_id, prediction_type):
    conn = sqlite3.connect('predictions.db')
    c = conn.cursor()
    if prediction_type == 'numerology':
        c.execute('UPDATE users SET numerology_count = numerology_count + 1 WHERE user_id = ?', (user_id,))
    elif prediction_type == 'astrology':
        c.execute('UPDATE users SET astrology_count = astrology_count + 1 WHERE user_id = ?', (user_id,))
    elif prediction_type == 'archetype':
        c.execute('UPDATE users SET archetype_count = archetype_count + 1 WHERE user_id = ?', (user_id,))
    conn.commit()
    conn.close()


def save_numerology_prediction(user_id, name, birth_date, birth_time, response):
    conn = sqlite3.connect('predictions.db')
    c = conn.cursor()
    c.execute('''
        INSERT INTO numerology_predictions (user_id, name, birth_date, birth_time, deepseek_response)
        VALUES (?, ?, ?, ?, ?)
    ''', (user_id, name, birth_date, birth_time, response))
    conn.commit()
    conn.close()


def save_astrology_prediction(user_id, name, birth_date, birth_time, city, country, response):
    conn = sqlite3.connect('predictions.db')
    c = conn.cursor()
    c.execute('''
        INSERT INTO astrology_predictions (user_id, name, birth_date, birth_time, birth_city, birth_country, deepseek_response)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (user_id, name, birth_date, birth_time, city, country, response))
    conn.commit()
    conn.close()


def save_archetype_prediction(user_id, name, birth_date, birth_time, city, country, response):
    conn = sqlite3.connect('predictions.db')
    c = conn.cursor()
    c.execute('''
        INSERT INTO archetype_predictions (user_id, name, birth_date, birth_time, birth_city, birth_country, deepseek_response)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (user_id, name, birth_date, birth_time, city, country, response))
    conn.commit()
    conn.close()