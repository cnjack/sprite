"""User storage service for managing user accounts."""

import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

from sprite.core.config import settings
from sprite.users.models import User, UserCreate, UserUpdate


class UserStorage:
    """Persistent storage for user accounts using SQLite."""

    def __init__(self, db_path: str | None = None):
        """Initialize storage with the given database path.

        Args:
            db_path: Path to SQLite database file. If None, uses settings.
        """
        self.db_path = Path(db_path or f"{settings.asset_data_path}/users.db")
        self._ensure_storage()

    def _ensure_storage(self) -> None:
        """Ensure database directory and tables exist."""
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_tables()

    def _init_tables(self) -> None:
        """Initialize database tables."""
        with self._get_connection() as conn:
            conn.executescript("""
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
                );

                CREATE TABLE IF NOT EXISTS user_projects (
                    id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    name TEXT NOT NULL,
                    description TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS user_assets (
                    id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    project_id TEXT NOT NULL,
                    name TEXT NOT NULL,
                    prompt TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'processing',
                    sprite_sheet_url TEXT,
                    metadata TEXT,
                    code TEXT,
                    quality_metrics TEXT,
                    error TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                    FOREIGN KEY (project_id) REFERENCES user_projects(id) ON DELETE CASCADE
                );

                CREATE INDEX IF NOT EXISTS idx_user_projects_user_id ON user_projects(user_id);
                CREATE INDEX IF NOT EXISTS idx_user_assets_user_id ON user_assets(user_id);
                CREATE INDEX IF NOT EXISTS idx_user_assets_project_id ON user_assets(project_id);
                CREATE INDEX IF NOT EXISTS idx_user_assets_status ON user_assets(status);
            """)

    @contextmanager
    def _get_connection(self):
        """Get database connection with context manager.

        Yields:
            sqlite3.Connection: Database connection
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _serialize_dict(self, data: dict | None) -> str | None:
        """Serialize dict to JSON string."""
        if data is None:
            return None
        import json
        return json.dumps(data, default=str)

    def _deserialize_dict(self, data: str | None) -> dict | None:
        """Deserialize JSON string to dict."""
        if data is None:
            return None
        import json
        return json.loads(data)

    # User operations
    def create_user(
        self,
        username: str,
        email: str,
        password_hash: str,
        display_name: str | None = None,
    ) -> User:
        """Create a new user.

        Args:
            username: Username for login
            email: User email address
            password_hash: Hashed password
            display_name: Optional display name

        Returns:
            Created user

        Raises:
            ValueError: If username or email already exists
        """
        user_id = str(uuid.uuid4())
        now = datetime.now().isoformat()

        try:
            with self._get_connection() as conn:
                conn.execute(
                    """
                    INSERT INTO users (id, username, email, password_hash, display_name, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (user_id, username, email, password_hash, display_name, now, now),
                )
        except sqlite3.IntegrityError as e:
            if "username" in str(e):
                raise ValueError(f"Username '{username}' already exists") from e
            if "email" in str(e):
                raise ValueError(f"Email '{email}' already exists") from e
            raise

        return User(
            id=user_id,
            username=username,
            email=email,
            password_hash=password_hash,
            display_name=display_name,
            is_active=True,
            created_at=datetime.fromisoformat(now),
            updated_at=datetime.fromisoformat(now),
        )

    def get_user_by_username(self, username: str) -> User | None:
        """Get a user by username.

        Args:
            username: Username to look up

        Returns:
            User if found, None otherwise
        """
        with self._get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM users WHERE username = ?", (username,)
            ).fetchone()

        if row:
            return self._row_to_user(row)
        return None

    def get_user_by_email(self, email: str) -> User | None:
        """Get a user by email.

        Args:
            email: Email address to look up

        Returns:
            User if found, None otherwise
        """
        with self._get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM users WHERE email = ?", (email,)
            ).fetchone()

        if row:
            return self._row_to_user(row)
        return None

    def get_user_by_id(self, user_id: str) -> User | None:
        """Get a user by ID.

        Args:
            user_id: User UUID

        Returns:
            User if found, None otherwise
        """
        with self._get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM users WHERE id = ?", (user_id,)
            ).fetchone()

        if row:
            return self._row_to_user(row)
        return None

    def update_user(self, user_id: str, update: UserUpdate) -> User | None:
        """Update a user's profile.

        Args:
            user_id: User UUID
            update: Update request

        Returns:
            Updated user if found, None otherwise
        """
        user = self.get_user_by_id(user_id)
        if not user:
            return None

        now = datetime.now().isoformat()
        display_name = update.display_name if update.display_name is not None else user.display_name
        bio = update.bio if update.bio is not None else user.bio
        avatar_url = update.avatar_url if update.avatar_url is not None else user.avatar_url

        with self._get_connection() as conn:
            conn.execute(
                """
                UPDATE users SET display_name = ?, bio = ?, avatar_url = ?, updated_at = ?
                WHERE id = ?
                """,
                (display_name, bio, avatar_url, now, user_id),
            )

        return User(
            id=user_id,
            username=user.username,
            email=user.email,
            password_hash=user.password_hash,
            display_name=display_name,
            bio=bio,
            avatar_url=avatar_url,
            is_active=user.is_active,
            created_at=user.created_at,
            updated_at=datetime.fromisoformat(now),
        )

    def _row_to_user(self, row: sqlite3.Row) -> User:
        """Convert database row to User model.

        Args:
            row: Database row

        Returns:
            User model
        """
        return User(
            id=row["id"],
            username=row["username"],
            email=row["email"],
            password_hash=row["password_hash"],
            display_name=row["display_name"],
            bio=row["bio"],
            avatar_url=row["avatar_url"],
            is_active=bool(row["is_active"]),
            created_at=datetime.fromisoformat(row["created_at"]),
            updated_at=datetime.fromisoformat(row["updated_at"]),
        )


# Global storage instance
user_storage = UserStorage()
