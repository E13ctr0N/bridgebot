"""
Local storage module for tracking sent TOR bridges.
Uses SQLite to store bridge hashes and timestamps.
"""

import sqlite3
import hashlib
import logging
from datetime import datetime
from typing import Set, Optional

logger = logging.getLogger(__name__)


class BridgeStorage:
    """SQLite-based storage for tracking sent TOR bridges."""
    
    def __init__(self, db_path: str = None):
        """Initialize the storage with SQLite database."""
        if db_path is None:
            # Use secure default path in user's home directory
            import os
            home_dir = os.path.expanduser("~")
            self.db_path = os.path.join(home_dir, ".tor-bridge-bot", "bridges.db")
            # Ensure directory exists
            os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        else:
            self.db_path = db_path
        self._init_database()
    
    def _init_database(self):
        """Create the database table if it doesn't exist."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS sent_bridges (
                        bridge_hash TEXT PRIMARY KEY,
                        timestamp TEXT NOT NULL,
                        bridge_type TEXT
                    )
                """)
                conn.commit()
                logger.info("Database initialized successfully")
        except sqlite3.Error as e:
            logger.error(f"Database initialization failed: {e}")
            raise
    
    def _hash_bridge(self, bridge_line: str) -> str:
        """Generate SHA256 hash of bridge line."""
        return hashlib.sha256(bridge_line.strip().encode('utf-8')).hexdigest()
    
    def is_bridge_sent(self, bridge_line: str) -> bool:
        """Check if a bridge has already been sent."""
        bridge_hash = self._hash_bridge(bridge_line)
        
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "SELECT 1 FROM sent_bridges WHERE bridge_hash = ?",
                    (bridge_hash,)
                )
                return cursor.fetchone() is not None
        except sqlite3.Error as e:
            logger.error(f"Error checking bridge status: {e}")
            return False
    
    def mark_bridge_sent(self, bridge_line: str, bridge_type: str = "obfs4") -> bool:
        """Mark a bridge as sent."""
        bridge_hash = self._hash_bridge(bridge_line)
        timestamp = datetime.utcnow().isoformat()
        
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT OR REPLACE INTO sent_bridges 
                    (bridge_hash, timestamp, bridge_type) 
                    VALUES (?, ?, ?)
                """, (bridge_hash, timestamp, bridge_type))
                conn.commit()
                logger.debug(f"Bridge marked as sent: {bridge_hash[:8]}...")
                return True
        except sqlite3.Error as e:
            logger.error(f"Error marking bridge as sent: {e}")
            return False
    
    def get_sent_bridges_count(self) -> int:
        """Get total number of sent bridges."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT COUNT(*) FROM sent_bridges")
                return cursor.fetchone()[0]
        except sqlite3.Error as e:
            logger.error(f"Error getting sent bridges count: {e}")
            return 0
    
    def cleanup_old_bridges(self, days: int = 30) -> int:
        """Remove bridges older than specified days."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    DELETE FROM sent_bridges 
                    WHERE datetime(timestamp) < datetime('now', '-{} days')
                """.format(days))
                deleted_count = cursor.rowcount
                conn.commit()
                logger.info(f"Cleaned up {deleted_count} old bridges")
                return deleted_count
        except sqlite3.Error as e:
            logger.error(f"Error cleaning up old bridges: {e}")
            return 0
