"""
Database models and operations using SQLite
Stores structured trend data for quick queries
"""
import sqlite3
import json
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional, Any
from loguru import logger
from backend.config import settings


class Database:
    """SQLite database manager for trend data"""
    
    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = db_path or settings.DATABASE_PATH
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_database()
    
    def _get_connection(self) -> sqlite3.Connection:
        """Get database connection with row factory"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def _init_database(self):
        """Initialize database tables"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # Trends table - main trend data
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS trends (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date DATE NOT NULL,
                source TEXT NOT NULL,
                keyword TEXT NOT NULL,
                country TEXT,
                volume INTEGER,
                growth_rate REAL,
                category TEXT,
                industry TEXT,
                is_spike BOOLEAN DEFAULT 0,
                metadata TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(date, source, keyword, country)
            )
        """)
        
        # Social posts table - sample posts driving trends
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS social_posts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                trend_id INTEGER,
                platform TEXT NOT NULL,
                post_id TEXT,
                author TEXT,
                content TEXT,
                engagement INTEGER,
                url TEXT,
                posted_at TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (trend_id) REFERENCES trends(id)
            )
        """)
        
        # Amazon products table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS amazon_products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date DATE NOT NULL,
                asin TEXT,
                title TEXT NOT NULL,
                category TEXT,
                rank INTEGER,
                price REAL,
                rating REAL,
                review_count INTEGER,
                url TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(date, asin)
            )
        """)
        
        # Spike events table - track viral moments
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS spike_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                keyword TEXT NOT NULL,
                detected_at DATE NOT NULL,
                platforms TEXT,
                spike_score REAL,
                description TEXT,
                metadata TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create indexes for better query performance
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_trends_date ON trends(date)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_trends_source ON trends(source)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_trends_industry ON trends(industry)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_trends_spike ON trends(is_spike)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_social_platform ON social_posts(platform)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_amazon_date ON amazon_products(date)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_spike_date ON spike_events(detected_at)")
        
        conn.commit()
        conn.close()
        logger.info(f"Database initialized at {self.db_path}")
    
    def insert_trend(self, trend_data: Dict[str, Any]) -> int:
        """Insert or update a trend record"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT OR REPLACE INTO trends 
                (date, source, keyword, country, volume, growth_rate, category, 
                 industry, is_spike, metadata)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                trend_data.get('date'),
                trend_data.get('source'),
                trend_data.get('keyword'),
                trend_data.get('country'),
                trend_data.get('volume'),
                trend_data.get('growth_rate'),
                trend_data.get('category'),
                trend_data.get('industry'),
                trend_data.get('is_spike', False),
                json.dumps(trend_data.get('metadata', {}))
            ))
            
            trend_id = cursor.lastrowid
            conn.commit()
            return trend_id
        except Exception as e:
            logger.error(f"Error inserting trend: {e}")
            conn.rollback()
            raise
        finally:
            conn.close()
    
    def insert_social_post(self, post_data: Dict[str, Any]) -> int:
        """Insert a social media post"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT INTO social_posts 
                (trend_id, platform, post_id, author, content, engagement, url, posted_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                post_data.get('trend_id'),
                post_data.get('platform'),
                post_data.get('post_id'),
                post_data.get('author'),
                post_data.get('content'),
                post_data.get('engagement'),
                post_data.get('url'),
                post_data.get('posted_at')
            ))
            
            post_id = cursor.lastrowid
            conn.commit()
            return post_id
        except Exception as e:
            logger.error(f"Error inserting social post: {e}")
            conn.rollback()
            raise
        finally:
            conn.close()
    
    def insert_amazon_product(self, product_data: Dict[str, Any]) -> int:
        """Insert Amazon product data"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT OR REPLACE INTO amazon_products 
                (date, asin, title, category, rank, price, rating, review_count, url)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                product_data.get('date'),
                product_data.get('asin'),
                product_data.get('title'),
                product_data.get('category'),
                product_data.get('rank'),
                product_data.get('price'),
                product_data.get('rating'),
                product_data.get('review_count'),
                product_data.get('url')
            ))
            
            product_id = cursor.lastrowid
            conn.commit()
            return product_id
        except Exception as e:
            logger.error(f"Error inserting Amazon product: {e}")
            conn.rollback()
            raise
        finally:
            conn.close()
    
    def insert_spike_event(self, spike_data: Dict[str, Any]) -> int:
        """Insert a spike event"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                INSERT INTO spike_events 
                (keyword, detected_at, platforms, spike_score, description, metadata)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                spike_data.get('keyword'),
                spike_data.get('detected_at'),
                json.dumps(spike_data.get('platforms', [])),
                spike_data.get('spike_score'),
                spike_data.get('description'),
                json.dumps(spike_data.get('metadata', {}))
            ))
            
            spike_id = cursor.lastrowid
            conn.commit()
            return spike_id
        except Exception as e:
            logger.error(f"Error inserting spike event: {e}")
            conn.rollback()
            raise
        finally:
            conn.close()
    
    def get_trends_by_date(self, date: str, source: Optional[str] = None) -> List[Dict]:
        """Get trends for a specific date"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        query = "SELECT * FROM trends WHERE date = ?"
        params = [date]
        
        if source:
            query += " AND source = ?"
            params.append(source)
        
        query += " ORDER BY volume DESC"
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        
        # Parse metadata JSON string to dict
        results = []
        for row in rows:
            trend = dict(row)
            if trend.get('metadata') and isinstance(trend['metadata'], str):
                try:
                    trend['metadata'] = json.loads(trend['metadata'])
                except:
                    trend['metadata'] = {}
            results.append(trend)
        
        return results
    
    def get_trends_by_industry(self, industry: str, days: int = 7) -> List[Dict]:
        """Get trends filtered by industry"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM trends 
            WHERE industry = ? 
            AND date >= date('now', ?)
            ORDER BY date DESC, volume DESC
        """, (industry, f'-{days} days'))
        
        rows = cursor.fetchall()
        conn.close()
        
        # Parse metadata JSON string to dict
        results = []
        for row in rows:
            trend = dict(row)
            if trend.get('metadata') and isinstance(trend['metadata'], str):
                try:
                    trend['metadata'] = json.loads(trend['metadata'])
                except:
                    trend['metadata'] = {}
            results.append(trend)
        
        return results
    
    def get_spike_events(self, days: int = 7) -> List[Dict]:
        """Get recent spike events"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM spike_events 
            WHERE detected_at >= date('now', ?)
            ORDER BY spike_score DESC, detected_at DESC
        """, (f'-{days} days',))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def get_trends_history(self, days: int = 7) -> List[Dict]:
        """Get trend history for the past N days"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM trends 
            WHERE date >= date('now', ?)
            ORDER BY date DESC, volume DESC
        """, (f'-{days} days',))
        
        rows = cursor.fetchall()
        conn.close()
        
        # Parse metadata JSON string to dict
        results = []
        for row in rows:
            trend = dict(row)
            if trend.get('metadata') and isinstance(trend['metadata'], str):
                try:
                    trend['metadata'] = json.loads(trend['metadata'])
                except:
                    trend['metadata'] = {}
            results.append(trend)
        
        return results
    
    def get_latest_trends(self, limit: int = 50) -> List[Dict]:
        """Get latest trends"""
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT * FROM trends 
            WHERE date = (SELECT MAX(date) FROM trends)
            ORDER BY volume DESC
            LIMIT ?
        """, (limit,))
        
        rows = cursor.fetchall()
        conn.close()
        
        # Parse metadata JSON string to dict
        results = []
        for row in rows:
            trend = dict(row)
            if trend.get('metadata') and isinstance(trend['metadata'], str):
                try:
                    trend['metadata'] = json.loads(trend['metadata'])
                except:
                    trend['metadata'] = {}
            results.append(trend)
        
        return results


# Global database instance
db = Database()

