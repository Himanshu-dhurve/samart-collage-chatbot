import sqlite3
from datetime import datetime

DB_PATH = "database/chat_history.db"

# -------------------------
# INIT DB
# -------------------------

def init_db():

    conn = sqlite3.connect(DB_PATH)

    cursor = conn.cursor()

    # Conversations Table
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            created_at TEXT
        )
        """
    )

    # Messages Table
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            conversation_id INTEGER,
            role TEXT,
            content TEXT,
            created_at TEXT
        )
        """
    )

    conn.commit()
    conn.close()

# -------------------------
# CREATE CONVERSATION
# -------------------------

def create_conversation(title):

    conn = sqlite3.connect(DB_PATH)

    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO conversations (
            title,
            created_at
        )
        VALUES (?, ?)
        """,
        (
            title,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )
    )

    conn.commit()

    conversation_id = cursor.lastrowid

    conn.close()

    return conversation_id

# -------------------------
# SAVE MESSAGE
# -------------------------

def save_message(conversation_id, role, content):

    conn = sqlite3.connect(DB_PATH)

    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO messages (
            conversation_id,
            role,
            content,
            created_at
        )
        VALUES (?, ?, ?, ?)
        """,
        (
            conversation_id,
            role,
            content,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )
    )

    conn.commit()
    conn.close()

# -------------------------
# GET CONVERSATIONS
# -------------------------

def get_conversations():

    conn = sqlite3.connect(DB_PATH)

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT id, title
        FROM conversations
        ORDER BY id DESC
        """
    )

    rows = cursor.fetchall()

    conn.close()

    return rows

# -------------------------
# GET MESSAGES
# -------------------------

def get_messages(conversation_id):

    conn = sqlite3.connect(DB_PATH)

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT role, content
        FROM messages
        WHERE conversation_id = ?
        ORDER BY id ASC
        """,
        (conversation_id,)
    )

    rows = cursor.fetchall()

    conn.close()

    return rows