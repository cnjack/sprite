#!/usr/bin/env python3
"""Database migration script to add user support to existing database.

This script migrates the existing assets.db to support user isolation.
It will:
1. Create users table if not exists
2. Add user_id column to projects and assets tables
3. Create a default 'system' user for existing data
4. Update existing records to belong to the system user

Usage:
    python migrate_to_users.py
"""

import sqlite3
import uuid
from datetime import datetime
from pathlib import Path


def get_connection(db_path: str) -> sqlite3.Connection:
    """Get database connection."""
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def migrate_database(db_path: str) -> None:
    """Run database migration."""
    print(f"Starting migration for database: {db_path}")

    if not Path(db_path).exists():
        print(f"Database not found at {db_path}. Nothing to migrate.")
        return

    conn = get_connection(db_path)
    cursor = conn.cursor()

    try:
        # Check if users table already exists
        cursor.execute("""
            SELECT name FROM sqlite_master
            WHERE type='table' AND name='users'
        """)
        users_exists = cursor.fetchone() is not None

        if users_exists:
            print("Users table already exists. Checking for user_id columns...")
        else:
            print("Creating users table...")
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id TEXT PRIMARY KEY,
                    username TEXT UNIQUE NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    display_name TEXT,
                    bio TEXT,
                    avatar_url TEXT,
                    is_active INTEGER DEFAULT 1,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
            """)

        # Check if user_id column exists in projects
        cursor.execute("PRAGMA table_info(projects)")
        projects_columns = {row[1] for row in cursor.fetchall()}

        if 'user_id' not in projects_columns:
            print("Adding user_id column to projects table...")
            cursor.execute("ALTER TABLE projects ADD COLUMN user_id TEXT")

        # Check if user_id column exists in assets
        cursor.execute("PRAGMA table_info(assets)")
        assets_columns = {row[1] for row in cursor.fetchall()}

        if 'user_id' not in assets_columns:
            print("Adding user_id column to assets table...")
            cursor.execute("ALTER TABLE assets ADD COLUMN user_id TEXT")

        # Create a default system user for existing data
        system_user_id = "00000000-0000-0000-0000-000000000001"
        now = datetime.now().isoformat()

        cursor.execute("""
            INSERT OR IGNORE INTO users
            (id, username, email, password_hash, display_name, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            system_user_id,
            "system",
            "system@sprite.local",
            "",  # Empty password - account is for data ownership only
            "System User",
            now,
            now
        ))

        # Update existing projects to belong to system user
        cursor.execute("""
            UPDATE projects
            SET user_id = ?
            WHERE user_id IS NULL
        """, (system_user_id,))
        projects_updated = cursor.rowcount

        # Update existing assets to belong to system user
        cursor.execute("""
            UPDATE assets
            SET user_id = ?
            WHERE user_id IS NULL
        """, (system_user_id,))
        assets_updated = cursor.rowcount

        # Create indexes for better performance
        print("Creating indexes...")
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_projects_user_id
            ON projects(user_id)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_assets_user_id
            ON assets(user_id)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_assets_project_id
            ON assets(project_id)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_assets_status
            ON assets(status)
        """)

        conn.commit()

        print("\n=== Migration Complete ===")
        print(f"Projects updated with user_id: {projects_updated}")
        print(f"Assets updated with user_id: {assets_updated}")
        print(f"System user ID: {system_user_id}")
        print("\nNote: The system user has an empty password and cannot be used for login.")
        print("Existing data is now associated with the system user for backward compatibility.")

    except Exception as e:
        conn.rollback()
        print(f"Migration failed: {e}")
        raise
    finally:
        conn.close()


def main() -> None:
    """Main entry point."""
    # Default database path
    db_path = Path(__file__).parent / "data" / "assets" / "assets.db"

    # Allow override via command line argument
    import sys
    if len(sys.argv) > 1:
        db_path = Path(sys.argv[1])

    migrate_database(str(db_path))


if __name__ == "__main__":
    main()
