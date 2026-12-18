
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "emails.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def create_tables():
    """Create the main emails table if it doesn't exist."""

    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS emails (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email_uid TEXT NOT NULL,
                mailbox TEXT NOT NULL DEFAULT 'INBOX',
                sender TEXT,
                title TEXT,
                body TEXT,
                category TEXT,
                confidence REAL,
                ml_category TEXT,
                needs_action INTEGER,
                action_reason TEXT,
                priority TEXT,
                reply_needed INTEGER,
                reply_suggestion TEXT,
                reviewed INTEGER DEFAULT 0,
                verified_category TEXT,
                UNIQUE(mailbox, email_uid)
            )
        """)


def ensure_ai_columns():
    """
    Add any missing columns to an existing emails table.
    Preserves existing emails and their data.
    """

    columns = {
        "confidence": "REAL",
        "ml_category": "TEXT",
        "needs_action": "INTEGER",
        "action_reason": "TEXT",
        "priority": "TEXT",
        "reply_needed": "INTEGER",
        "reply_suggestion": "TEXT",
        "reviewed": "INTEGER DEFAULT 0",
        "verified_category": "TEXT"
    }

    with get_connection() as conn:
        existing = {
            row[1]
            for row in conn.execute("PRAGMA table_info(emails)")
        }

        for column, data_type in columns.items():
            if column not in existing:
                conn.execute(
                    f"ALTER TABLE emails ADD COLUMN {column} {data_type}"
                )


def save_email(email_uid, sender, title, body, mailbox="INBOX"):
    """Save an email if it doesn't already exist."""

    with get_connection() as conn:
        cursor = conn.execute("""
            INSERT OR IGNORE INTO emails
            (email_uid, mailbox, sender, title, body)
            VALUES (?, ?, ?, ?, ?)
        """, (str(email_uid), mailbox, sender, title, body))

        return cursor.rowcount == 1


def update_ai_analysis(
    email_uid,
    ml_category,
    final_category,
    needs_action,
    action_reason,
    priority,
    reply_needed,
    reply_suggestion,
    mailbox="INBOX"
):
    """Save ML classification and Ollama analysis."""

    with get_connection() as conn:
        conn.execute("""
            UPDATE emails
            SET
                ml_category = ?,
                category = ?,
                needs_action = ?,
                action_reason = ?,
                priority = ?,
                reply_needed = ?,
                reply_suggestion = ?
            WHERE email_uid = ? AND mailbox = ?
        """, (
            ml_category,
            final_category,
            needs_action,
            action_reason,
            priority,
            reply_needed,
            reply_suggestion,
            str(email_uid),
            mailbox
        ))


def get_emails_to_review(limit=50):
    """Get classified emails that haven't been reviewed."""

    with get_connection() as conn:
        conn.row_factory = sqlite3.Row

        rows = conn.execute("""
            SELECT email_uid, sender, title, body, category, mailbox
            FROM emails
            WHERE category IS NOT NULL
              AND category != ''
              AND reviewed = 0
            ORDER BY id DESC
            LIMIT ?
        """, (limit,)).fetchall()

        return [dict(row) for row in rows]


def mark_email_reviewed(
    email_uid,
    verified_category,
    mailbox="INBOX"
):
    """Accept the predicted category."""

    with get_connection() as conn:
        cursor = conn.execute("""
            UPDATE emails
            SET
                reviewed = 1,
                verified_category = ?
            WHERE email_uid = ? AND mailbox = ?
        """, (
            verified_category,
            str(email_uid),
            mailbox
        ))

        return cursor.rowcount == 1


def correct_email_category(
    email_uid,
    corrected_category,
    mailbox="INBOX"
):
    """Correct a category and save the verified label."""

    with get_connection() as conn:
        cursor = conn.execute("""
            UPDATE emails
            SET
                category = ?,
                verified_category = ?,
                reviewed = 1
            WHERE email_uid = ? AND mailbox = ?
        """, (
            corrected_category,
            corrected_category,
            str(email_uid),
            mailbox
        ))

        if cursor.rowcount == 0:
            raise ValueError("Email not found in database")


if __name__ == "__main__":
    create_tables()
    ensure_ai_columns()
    print("Database ready!")
