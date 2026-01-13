import sqlite3
from app.database import DATABASE_URL

def initialize_database():
    db_path = DATABASE_URL.split("sqlite:///./")[-1]
    print(f"Using database at: {db_path}")

    connection = sqlite3.connect(db_path)
    cursor = connection.cursor()

    # Create users table if it doesn't exist
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            username TEXT UNIQUE,
            password_hash TEXT
        )
    ''')

    # Insert hardcoded admin accounts
    admin_accounts = [
        ('1111', '$2b$12$KIXQ1e1Gz1J8Q9Q9Q9Q9QOe1Gz1J8Q9Q9Q9Q9Q9Q9Q9Q9Q9Q9Q'),  # Hashed password for '1111'
        ('2222', '$2b$12$KIXQ1e1Gz1J8Q9Q9Q9Q9QOe1Gz1J8Q9Q9Q9Q9Q9Q9Q9Q9Q9Q9Q')   # Hashed password for '2222'
    ]

    for username, hashed_password in admin_accounts:
        try:
            cursor.execute('INSERT INTO users (username, password_hash) VALUES (?, ?)', (username, hashed_password))
        except sqlite3.IntegrityError:
            pass  # Skip if the account already exists

    connection.commit()
    connection.close()

# Initialize the database when the app starts
initialize_database()