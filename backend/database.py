
import sqlite3
import json
from pathlib import Path

DB_PATH = Path("image_registry.db")


# Connect to database
def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# Create database tables
def initialize_database():
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS creator_keys (
                key_id TEXT PRIMARY KEY,
                public_key TEXT NOT NULL
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS image_records (
                record_id TEXT PRIMARY KEY,
                key_id TEXT NOT NULL,
                manifest TEXT NOT NULL,
                signature TEXT NOT NULL,
                created_at TEXT NOT NULL,
                image_path TEXT,
                FOREIGN KEY (key_id)
                REFERENCES creator_keys(key_id)
            )
        """)

        # Add image_path to an existing database if missing
        cursor.execute("PRAGMA table_info(image_records)")
        columns = [row[1] for row in cursor.fetchall()]

        if "image_path" not in columns:
            cursor.execute("""
                ALTER TABLE image_records
                ADD COLUMN image_path TEXT
            """)

        conn.commit()

    finally:
        conn.close()


# Save creator public key
def save_public_key(key_id, public_key):
    conn = get_connection()

    try:
        conn.execute("""
            INSERT OR REPLACE INTO creator_keys
            (key_id, public_key)
            VALUES (?, ?)
        """, (key_id, public_key))

        conn.commit()
    finally:
        conn.close()


# Retrieve public key
def get_public_key(key_id):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT public_key
            FROM creator_keys
            WHERE key_id = ?
        """, (key_id,))

        result = cursor.fetchone()
        return result[0] if result else None

    finally:
        conn.close()


# Save signed image record
def save_image_record(manifest, signature, image_path=None):
    conn = get_connection()

    try:
        conn.execute("""
            INSERT INTO image_records
            (record_id, key_id, manifest, signature, created_at, image_path)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            manifest["record_id"],
            manifest["key_id"],
            json.dumps(manifest, sort_keys=True),
            signature,
            manifest["timestamp"],
            str(image_path) if image_path else None
        ))

        conn.commit()

    finally:
        conn.close()


# Retrieve image record
def get_image_record(record_id):
    conn = get_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            SELECT record_id, key_id, manifest,
                   signature, created_at, image_path
            FROM image_records
            WHERE record_id = ?
        """, (record_id,))

        result = cursor.fetchone()

        if result is None:
            return None

        return {
            "record_id": result[0],
            "key_id": result[1],
            "manifest": json.loads(result[2]),
            "signature": result[3],
            "created_at": result[4],
            "image_path": result[5]
        }

    finally:
        conn.close()


if __name__ == "__main__":
    initialize_database()

    print("Database initialized successfully!")
    print("Database:", DB_PATH)
