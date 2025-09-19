import sqlite3

DATABASE_NAME = 'database.db'

def connect_db():
    return sqlite3.connect(DATABASE_NAME)

def setup_database():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS reviews (
            id INTEGER PRIMARY KEY,
            service_name TEXT NOT NULL UNIQUE,
            google_search_result TEXT,
            mistral_script TEXT,
            subtitles TEXT,
            post_text TEXT,
            video_source_url TEXT,
            local_video_path TEXT,
            local_audio_path TEXT,
            final_video_path TEXT
        )
    ''')
    conn.commit()
    conn.close()

def add_services(service_list):
    conn = connect_db()
    cursor = conn.cursor()
    for service in service_list:
        try:
            cursor.execute("INSERT INTO reviews (service_name) VALUES (?)", (service,))
            print(f"✅ Сервис '{service}' добавлен в базу данных.")
        except sqlite3.IntegrityError:
            print(f"⚠️ Сервис '{service}' уже существует.")
    conn.commit()
    conn.close()

def get_pending_services():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT service_name FROM reviews WHERE final_video_path IS NULL")
    services = [row[0] for row in cursor.fetchall()]
    conn.close()
    return services

def update_service_data(service_name, column, data):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute(f"UPDATE reviews SET {column} = ? WHERE service_name = ?", (data, service_name))
    conn.commit()
    conn.close()
    print(f"-> Данные для '{service_name}' в колонке '{column}' обновлены.")