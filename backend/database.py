import sqlite3
import os

# Define the absolute path for the SQLite database file
# Placing it in the backend directory
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "asr_database.db")

def get_db_connection():
    """
    Establish a connection to the SQLite database.
    Returns:
        sqlite3.Connection: Connection object with row factory set to sqlite3.Row
                            for dictionary-like access to query results.
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Enables access by column name: row['filename']
    return conn

def init_db():
    """
    Initializes the SQLite database. Creates the transcriptions table
    if it does not already exist.
    """
    create_table_query = """
    CREATE TABLE IF NOT EXISTS transcriptions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        filename TEXT NOT NULL,
        arabic_text TEXT NOT NULL,
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    );
    """
    conn = get_db_connection()
    try:
        with conn:
            conn.execute(create_table_query)
        print(f"[Database] SQLite database initialized successfully at: {DB_PATH}")
    except sqlite3.Error as e:
        print(f"[Database Error] Failed to initialize database: {e}")
    finally:
        conn.close()

def insert_transcription(filename, arabic_text):
    """
    Inserts a new transcription record into the database.
    
    Args:
        filename (str): The name of the audio file.
        arabic_text (str): The transcribed Arabic text.
        
    Returns:
        int: The ID of the newly inserted row, or None if insertion failed.
    """
    insert_query = """
    INSERT INTO transcriptions (filename, arabic_text)
    VALUES (?, ?);
    """
    conn = get_db_connection()
    new_row_id = None
    try:
        with conn:
            cursor = conn.execute(insert_query, (filename, arabic_text))
            new_row_id = cursor.lastrowid
        print(f"[Database] Inserted transcription for '{filename}' with ID {new_row_id}")
    except sqlite3.Error as e:
        print(f"[Database Error] Failed to insert transcription: {e}")
    finally:
        conn.close()
    return new_row_id

def get_history():
    """
    Retrieves all past transcriptions, ordered by the newest first.
    
    Returns:
        list of dict: A list of dictionaries, where each dict represents a row
                      with keys: 'id', 'filename', 'arabic_text', and 'timestamp'.
    """
    select_query = """
    SELECT id, filename, arabic_text, timestamp
    FROM transcriptions
    ORDER BY timestamp DESC;
    """
    conn = get_db_connection()
    history = []
    try:
        cursor = conn.cursor()
        cursor.execute(select_query)
        rows = cursor.fetchall()
        # Convert sqlite3.Row items to standard dictionaries
        for row in rows:
            history.append({
                "id": row["id"],
                "filename": row["filename"],
                "arabic_text": row["arabic_text"],
                "timestamp": row["timestamp"]
            })
    except sqlite3.Error as e:
        print(f"[Database Error] Failed to fetch history: {e}")
    finally:
        conn.close()
    return history

if __name__ == "__main__":
    # Test script initialization
    init_db()
