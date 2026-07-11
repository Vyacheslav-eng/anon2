import sqlite3
import random
import string


DB_NAME = "database.sqlite3"


def connect():
    return sqlite3.connect(DB_NAME)



def create_tables():

    db = connect()
    cursor = db.cursor()


    # =====================
    # USERS
    # =====================

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        telegram_id INTEGER UNIQUE,
        username TEXT,
        link_code TEXT UNIQUE
    )
    """)



    # =====================
    # MESSAGES
    # =====================

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,

        sender_id INTEGER,
        sender_username TEXT,

        receiver_id INTEGER,
        receiver_username TEXT,

        receiver_message_id INTEGER,

        message_text TEXT,

        deleted INTEGER DEFAULT 0
    )
    """)



    # =====================
    # SESSIONS
    # =====================

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS active_sessions (
        user_id INTEGER UNIQUE,
        target_id INTEGER,
        menu_message_id INTEGER
    )
    """)



    # =====================
    # REPLIES
    # =====================

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS replies (
        message_id INTEGER UNIQUE,
        sender_id INTEGER
    )
    """)



    db.commit()
    db.close()





# =====================
# CODE
# =====================


def generate_code(length=10):

    chars = string.ascii_letters + string.digits

    return ''.join(
        random.choice(chars)
        for _ in range(length)
    )





# =====================
# USERS
# =====================


def get_user(telegram_id):

    db = connect()
    cursor = db.cursor()


    cursor.execute(
        """
        SELECT *
        FROM users
        WHERE telegram_id=?
        """,
        (telegram_id,)
    )


    user = cursor.fetchone()

    db.close()

    return user





def create_user(
    telegram_id,
    username
):

    db = connect()
    cursor = db.cursor()


    code = generate_code()


    cursor.execute(
        """
        INSERT INTO users
        (
        telegram_id,
        username,
        link_code
        )
        VALUES (?,?,?)
        """,
        (
            telegram_id,
            username,
            code
        )
    )


    db.commit()
    db.close()


    return code





def get_user_by_code(code):

    db = connect()
    cursor = db.cursor()


    cursor.execute(
        """
        SELECT *
        FROM users
        WHERE link_code=?
        """,
        (code,)
    )


    user = cursor.fetchone()


    db.close()

    return user





# =====================
# SESSION
# =====================


def set_session(
    user_id,
    target_id,
    menu_message_id=None
):

    db = connect()
    cursor = db.cursor()


    cursor.execute(
        """
        INSERT OR REPLACE INTO active_sessions
        (
        user_id,
        target_id,
        menu_message_id
        )
        VALUES (?,?,?)
        """,
        (
            user_id,
            target_id,
            menu_message_id
        )
    )


    db.commit()
    db.close()





def get_session(user_id):

    db = connect()
    cursor = db.cursor()


    cursor.execute(
        """
        SELECT target_id, menu_message_id
        FROM active_sessions
        WHERE user_id=?
        """,
        (user_id,)
    )


    result = cursor.fetchone()


    db.close()


    if result:
        return result


    return None




def get_menu_message(user_id):

    db = connect()
    cursor = db.cursor()


    cursor.execute(
        """
        SELECT menu_message_id
        FROM active_sessions
        WHERE user_id=?
        """,
        (user_id,)
    )


    result = cursor.fetchone()


    db.close()


    if result:
        return result[0]


    return None





def delete_session(user_id):

    db = connect()
    cursor = db.cursor()


    cursor.execute(
        """
        DELETE FROM active_sessions
        WHERE user_id=?
        """,
        (user_id,)
    )


    db.commit()
    db.close()





# =====================
# MESSAGES
# =====================


def save_message(
    sender_id,
    sender_username,
    receiver_id,
    receiver_username,
    receiver_message_id,
    message_text
):

    db = connect()
    cursor = db.cursor()


    cursor.execute(
        """
        INSERT INTO messages
        (
        sender_id,
        sender_username,

        receiver_id,
        receiver_username,

        receiver_message_id,

        message_text
        )

        VALUES (?,?,?,?,?,?)
        """,
        (
            sender_id,
            sender_username,

            receiver_id,
            receiver_username,

            receiver_message_id,

            message_text
        )
    )


    db.commit()
    db.close()





def get_last_message(sender_id):

    db = connect()
    cursor = db.cursor()


    cursor.execute(
        """
        SELECT *
        FROM messages

        WHERE sender_id=?

        ORDER BY id DESC

        LIMIT 1
        """,
        (sender_id,)
    )


    result = cursor.fetchone()


    db.close()


    return result





def mark_deleted(message_id):

    db = connect()
    cursor = db.cursor()


    cursor.execute(
        """
        UPDATE messages

        SET deleted=1

        WHERE id=?
        """,
        (message_id,)
    )


    db.commit()
    db.close()





# =====================
# REPLIES
# =====================

def save_last_contact(user_id, target):
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute("""
    INSERT OR REPLACE INTO contacts(user_id,target)
    VALUES (?,?)
    """, (user_id,target))

    conn.commit()
    conn.close()

def get_last_contact(user_id):
    conn = sqlite3.connect("database.db")
    cur = conn.cursor()

    cur.execute(
        "SELECT target FROM contacts WHERE user_id=?",
        (user_id,)
    )

    row = cur.fetchone()

    conn.close()

    return row[0] if row else None
def save_reply(
    message_id,
    sender_id
):

    db = connect()
    cursor = db.cursor()


    cursor.execute(
        """
        INSERT OR REPLACE INTO replies

        (
        message_id,
        sender_id
        )

        VALUES (?,?)
        """,
        (
            message_id,
            sender_id
        )
    )


    db.commit()
    db.close()





def get_reply_sender(message_id):

    db = connect()
    cursor = db.cursor()


    cursor.execute(
        """
        SELECT sender_id

        FROM replies

        WHERE message_id=?
        """,
        (message_id,)
    )


    result = cursor.fetchone()


    db.close()


    if result:
        return result[0]


    return None