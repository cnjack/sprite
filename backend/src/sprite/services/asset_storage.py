"""Asset storage service for persisting projects and assets using SQLite."""

import json
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

from sprite.core.config import settings
from sprite.models.asset import Asset, AssetStatus, AssetSummary, Project, ProjectSummary
from sprite.models.quality import QualityMetrics
from sprite.models.requests import SpriteMetadata


class AssetStorage:
    """Persistent storage for projects and assets using SQLite."""

    def __init__(self, db_path: str | None = None):
        """Initialize storage with the given database path.

        Args:
            db_path: Path to SQLite database file. If None, uses settings.
        """
        self.db_path = Path(db_path or f"{settings.asset_data_path}/assets.db")
        self._ensure_storage()

    def _ensure_storage(self) -> None:
        """Ensure database directory and tables exist."""
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_tables()

    def _init_tables(self) -> None:
        """Initialize database tables with user support."""
        with self._get_connection() as conn:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS projects (
                    id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    name TEXT NOT NULL,
                    description TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS assets (
                    id TEXT PRIMARY KEY,
                    user_id TEXT NOT NULL,
                    project_id TEXT NOT NULL,
                    name TEXT NOT NULL,
                    prompt TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'processing',
                    sprite_sheet_url TEXT,
                    metadata TEXT,
                    quality_metrics TEXT,
                    error TEXT,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                    FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
                );

                CREATE INDEX IF NOT EXISTS idx_projects_user_id ON projects(user_id);
                CREATE INDEX IF NOT EXISTS idx_assets_user_id ON assets(user_id);
                CREATE INDEX IF NOT EXISTS idx_assets_project_id ON assets(project_id);
                CREATE INDEX IF NOT EXISTS idx_assets_status ON assets(status);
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
        return json.dumps(data, default=str)

    def _deserialize_dict(self, data: str | None) -> dict | None:
        """Deserialize JSON string to dict."""
        if data is None:
            return None
        return json.loads(data)

    def _row_to_asset(self, row: sqlite3.Row) -> Asset:
        """Convert database row to Asset model.

        Args:
            row: Database row

        Returns:
            Asset model
        """
        metadata = None
        if row["metadata"]:
            metadata = SpriteMetadata.model_validate(json.loads(row["metadata"]))

        quality_metrics = None
        if row["quality_metrics"]:
            quality_metrics = QualityMetrics.model_validate(json.loads(row["quality_metrics"]))

        return Asset(
            id=row["id"],
            project_id=row["project_id"],
            name=row["name"],
            prompt=row["prompt"],
            status=AssetStatus(row["status"]),
            sprite_sheet_url=row["sprite_sheet_url"],
            metadata=metadata,
            quality_metrics=quality_metrics,
            error=row["error"],
            created_at=datetime.fromisoformat(row["created_at"]),
            updated_at=datetime.fromisoformat(row["updated_at"]),
        )

    # Project operations
    def create_project(
        self,
        user_id: str,
        name: str,
        description: str | None = None,
    ) -> Project:
        """Create a new project for a user.

        Args:
            user_id: User UUID
            name: Project name
            description: Optional project description

        Returns:
            Created project
        """
        project_id = str(uuid.uuid4())
        now = datetime.now().isoformat()

        with self._get_connection() as conn:
            conn.execute(
                """
                INSERT INTO projects (id, user_id, name, description, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (project_id, user_id, name, description, now, now),
            )

        return Project(
            id=project_id,
            name=name,
            description=description,
            created_at=datetime.fromisoformat(now),
            updated_at=datetime.fromisoformat(now),
        )

    def get_project(
        self,
        project_id: str,
        user_id: str | None = None,
    ) -> Project | None:
        """Get a project by ID.

        Args:
            project_id: Project UUID
            user_id: Optional user ID for authorization

        Returns:
            Project if found, None otherwise
        """
        with self._get_connection() as conn:
            if user_id:
                row = conn.execute(
                    "SELECT * FROM projects WHERE id = ? AND user_id = ?",
                    (project_id, user_id),
                ).fetchone()
            else:
                row = conn.execute(
                    "SELECT * FROM projects WHERE id = ?", (project_id,)
                ).fetchone()

        if row:
            return Project(
                id=row["id"],
                name=row["name"],
                description=row["description"],
                created_at=datetime.fromisoformat(row["created_at"]),
                updated_at=datetime.fromisoformat(row["updated_at"]),
            )
        return None

    def update_project(
        self,
        project_id: str,
        name: str | None = None,
        description: str | None = None,
        user_id: str | None = None,
    ) -> Project | None:
        """Update a project.

        Args:
            project_id: Project UUID
            name: New name (optional)
            description: New description (optional)
            user_id: Optional user ID for authorization

        Returns:
            Updated project if found, None otherwise
        """
        project = self.get_project(project_id, user_id)
        if not project:
            return None

        now = datetime.now().isoformat()
        new_name = name if name is not None else project.name
        new_description = (
            description if description is not None else project.description
        )

        with self._get_connection() as conn:
            conn.execute(
                """
                UPDATE projects SET name = ?, description = ?, updated_at = ?
                WHERE id = ?
                """,
                (new_name, new_description, now, project_id),
            )

        return Project(
            id=project_id,
            name=new_name,
            description=new_description,
            created_at=project.created_at,
            updated_at=datetime.fromisoformat(now),
        )

    def delete_project(
        self,
        project_id: str,
        user_id: str | None = None,
    ) -> bool:
        """Delete a project and all its assets.

        Args:
            project_id: Project UUID
            user_id: Optional user ID for authorization

        Returns:
            True if deleted, False if not found
        """
        with self._get_connection() as conn:
            # Check if project exists
            if user_id:
                row = conn.execute(
                    "SELECT id FROM projects WHERE id = ? AND user_id = ?",
                    (project_id, user_id),
                ).fetchone()
            else:
                row = conn.execute(
                    "SELECT id FROM projects WHERE id = ?", (project_id,)
                ).fetchone()

            if not row:
                return False

            # Delete assets first (cascade should handle this, but be explicit)
            conn.execute("DELETE FROM assets WHERE project_id = ?", (project_id,))
            # Delete project
            conn.execute("DELETE FROM projects WHERE id = ?", (project_id,))
            return True

    def list_projects(
        self,
        user_id: str | None = None,
    ) -> list[ProjectSummary]:
        """List all projects for a user.

        Args:
            user_id: User ID to filter projects

        Returns:
            List of project summaries
        """
        with self._get_connection() as conn:
            if user_id:
                rows = conn.execute(
                    """
                    SELECT p.*, COUNT(a.id) as asset_count
                    FROM projects p
                    LEFT JOIN assets a ON p.id = a.project_id AND a.user_id = ?
                    WHERE p.user_id = ?
                    GROUP BY p.id
                    ORDER BY p.created_at DESC
                    """,
                    (user_id, user_id),
                ).fetchall()
            else:
                rows = conn.execute(
                    """
                    SELECT p.*, COUNT(a.id) as asset_count
                    FROM projects p
                    LEFT JOIN assets a ON p.id = a.project_id
                    GROUP BY p.id
                    ORDER BY p.created_at DESC
                """
                ).fetchall()

        return [
            ProjectSummary(
                id=row["id"],
                name=row["name"],
                description=row["description"],
                asset_count=row["asset_count"],
                created_at=datetime.fromisoformat(row["created_at"]),
            )
            for row in rows
        ]

    # Asset operations
    def create_asset(
        self,
        user_id: str,
        project_id: str,
        name: str,
        prompt: str,
    ) -> Asset:
        """Create a new asset in a project.

        Args:
            user_id: User UUID
            project_id: Parent project ID
            name: Asset name
            prompt: Generation prompt

        Returns:
            Created asset
        """
        asset_id = str(uuid.uuid4())
        now = datetime.now().isoformat()

        with self._get_connection() as conn:
            conn.execute(
                """
                INSERT INTO assets (id, user_id, project_id, name, prompt, status, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    asset_id,
                    user_id,
                    project_id,
                    name,
                    prompt,
                    AssetStatus.PROCESSING.value,
                    now,
                    now,
                ),
            )

        return Asset(
            id=asset_id,
            project_id=project_id,
            name=name,
            prompt=prompt,
            status=AssetStatus.PROCESSING,
            created_at=datetime.fromisoformat(now),
            updated_at=datetime.fromisoformat(now),
        )

    def get_asset(
        self,
        asset_id: str,
        user_id: str | None = None,
    ) -> Asset | None:
        """Get an asset by ID.

        Args:
            asset_id: Asset UUID
            user_id: Optional user ID for authorization

        Returns:
            Asset if found, None otherwise
        """
        with self._get_connection() as conn:
            if user_id:
                row = conn.execute(
                    "SELECT * FROM assets WHERE id = ? AND user_id = ?",
                    (asset_id, user_id),
                ).fetchone()
            else:
                row = conn.execute(
                    "SELECT * FROM assets WHERE id = ?", (asset_id,)
                ).fetchone()

        if not row:
            return None

        return self._row_to_asset(row)

    def update_asset(self, asset: Asset) -> Asset:
        """Update an existing asset.

        Args:
            asset: Asset to update

        Returns:
            Updated asset
        """
        now = datetime.now().isoformat()
        asset.updated_at = datetime.fromisoformat(now)

        with self._get_connection() as conn:
            conn.execute(
                """
                UPDATE assets SET
                    name = ?,
                    prompt = ?,
                    status = ?,
                    sprite_sheet_url = ?,
                    metadata = ?,
                    quality_metrics = ?,
                    error = ?,
                    updated_at = ?
                WHERE id = ?
                """,
                (
                    asset.name,
                    asset.prompt,
                    asset.status.value,
                    asset.sprite_sheet_url,
                    self._serialize_dict(
                        asset.metadata.model_dump() if asset.metadata else None
                    ),
                    self._serialize_dict(
                        asset.quality_metrics.model_dump()
                        if asset.quality_metrics
                        else None
                    ),
                    asset.error,
                    now,
                    asset.id,
                ),
            )

        return asset

    def delete_asset(
        self,
        asset_id: str,
        user_id: str | None = None,
    ) -> bool:
        """Delete an asset.

        Args:
            asset_id: Asset UUID
            user_id: Optional user ID for authorization

        Returns:
            True if deleted, False if not found
        """
        with self._get_connection() as conn:
            if user_id:
                cursor = conn.execute(
                    "DELETE FROM assets WHERE id = ? AND user_id = ?",
                    (asset_id, user_id),
                )
            else:
                cursor = conn.execute(
                    "DELETE FROM assets WHERE id = ?", (asset_id,)
                )
            return cursor.rowcount > 0

    def list_assets(
        self,
        user_id: str | None = None,
        project_id: str | None = None,
    ) -> list[AssetSummary]:
        """List assets, optionally filtered by user and project.

        Args:
            user_id: Optional user filter
            project_id: Optional project filter

        Returns:
            List of asset summaries
        """
        with self._get_connection() as conn:
            if user_id and project_id:
                rows = conn.execute(
                    """
                    SELECT * FROM assets
                    WHERE user_id = ? AND project_id = ?
                    ORDER BY created_at DESC
                    """,
                    (user_id, project_id),
                ).fetchall()
            elif user_id:
                rows = conn.execute(
                    """
                    SELECT * FROM assets
                    WHERE user_id = ?
                    ORDER BY created_at DESC
                    """,
                    (user_id,),
                ).fetchall()
            elif project_id:
                rows = conn.execute(
                    """
                    SELECT * FROM assets
                    WHERE project_id = ?
                    ORDER BY created_at DESC
                    """,
                    (project_id,),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM assets ORDER BY created_at DESC"
                ).fetchall()

        summaries = []
        for row in rows:
            prompt = row["prompt"]
            prompt_summary = prompt[:100] + "..." if len(prompt) > 100 else prompt
            summaries.append(
                AssetSummary(
                    id=row["id"],
                    project_id=row["project_id"],
                    name=row["name"],
                    status=AssetStatus(row["status"]),
                    prompt_summary=prompt_summary,
                    created_at=datetime.fromisoformat(row["created_at"]),
                )
            )
        return summaries

    def get_full_assets(
        self,
        project_id: str,
        user_id: str | None = None,
    ) -> list[Asset]:
        """Get full asset objects for a project.

        Args:
            project_id: Project UUID
            user_id: Optional user ID for authorization

        Returns:
            List of assets
        """
        with self._get_connection() as conn:
            if user_id:
                rows = conn.execute(
                    """
                    SELECT * FROM assets
                    WHERE project_id = ? AND user_id = ?
                    ORDER BY created_at DESC
                    """,
                    (project_id, user_id),
                ).fetchall()
            else:
                rows = conn.execute(
                    """
                    SELECT * FROM assets
                    WHERE project_id = ?
                    ORDER BY created_at DESC
                    """,
                    (project_id,),
                ).fetchall()

        return [self._row_to_asset(row) for row in rows]


# Global storage instance
asset_storage = AssetStorage()
