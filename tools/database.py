"""
TravelBuddy AI - Database Manager
SQLite database for storing trip plans and user sessions
"""

import sqlite3
import json
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any


class TripDatabase:
    """Manages trip data persistence"""
    
    def __init__(self, db_path: str = "data/travelbuddy.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.init_database()
    
    def init_database(self):
        """Initialize database tables"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Trips table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS trips (
                    trip_id TEXT PRIMARY KEY,
                    destination TEXT NOT NULL,
                    duration_days INTEGER NOT NULL,
                    total_budget REAL,
                    estimated_cost REAL,
                    departure_date TEXT,
                    num_travelers INTEGER DEFAULT 1,
                    trip_type TEXT,
                    trip_data JSON,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # User sessions table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS sessions (
                    session_id TEXT PRIMARY KEY,
                    user_context JSON,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Search history table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS search_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT,
                    search_type TEXT,
                    search_params JSON,
                    results JSON,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (session_id) REFERENCES sessions(session_id)
                )
            """)
            
            conn.commit()
    
    def save_trip(self, trip_data: Dict[str, Any]) -> str:
        """Save or update a trip plan"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            trip_id = trip_data.get("trip_id", f"trip_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
            
            cursor.execute("""
                INSERT OR REPLACE INTO trips (
                    trip_id, destination, duration_days, total_budget,
                    estimated_cost, departure_date, num_travelers,
                    trip_type, trip_data, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                trip_id,
                trip_data.get("destination"),
                trip_data.get("duration_days"),
                trip_data.get("total_budget"),
                trip_data.get("estimated_cost"),
                trip_data.get("departure_date"),
                trip_data.get("num_travelers", 1),
                trip_data.get("trip_type"),
                json.dumps(trip_data),
                datetime.now()
            ))
            
            conn.commit()
            return trip_id
    
    def get_trip(self, trip_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve a trip by ID"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT trip_data FROM trips WHERE trip_id = ?", (trip_id,))
            result = cursor.fetchone()
            
            if result:
                return json.loads(result[0])
            return None
    
    def list_trips(self, limit: int = 10) -> List[Dict[str, Any]]:
        """List recent trips"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT trip_id, destination, duration_days, total_budget, created_at
                FROM trips
                ORDER BY created_at DESC
                LIMIT ?
            """, (limit,))
            
            trips = []
            for row in cursor.fetchall():
                trips.append({
                    "trip_id": row[0],
                    "destination": row[1],
                    "duration_days": row[2],
                    "total_budget": row[3],
                    "created_at": row[4]
                })
            
            return trips
    
    def save_session(self, session_id: str, context: Dict[str, Any]):
        """Save user session data"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO sessions (session_id, user_context, last_activity)
                VALUES (?, ?, ?)
            """, (session_id, json.dumps(context), datetime.now()))
            conn.commit()
    
    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve session data"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT user_context FROM sessions WHERE session_id = ?", (session_id,))
            result = cursor.fetchone()
            
            if result:
                return json.loads(result[0])
            return None
    
    def save_search_history(self, session_id: str, search_type: str, 
                           params: Dict[str, Any], results: List[Dict[str, Any]]):
        """Save search history for analysis"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO search_history (session_id, search_type, search_params, results)
                VALUES (?, ?, ?, ?)
            """, (session_id, search_type, json.dumps(params), json.dumps(results)))
            conn.commit()
