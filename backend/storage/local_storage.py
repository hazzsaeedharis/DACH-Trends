"""
Local file storage manager
Stores trend data as JSON files organized by date
"""
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional
from loguru import logger
from backend.config import settings


class LocalStorage:
    """Manages local file storage for trend data"""
    
    def __init__(self, base_dir: Optional[Path] = None):
        self.base_dir = base_dir or settings.DATA_DIR
        self.base_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"LocalStorage initialized at {self.base_dir}")
    
    def _get_date_dir(self, date: str) -> Path:
        """Get directory for a specific date (YYYY-MM-DD)"""
        date_dir = self.base_dir / "trends" / date
        date_dir.mkdir(parents=True, exist_ok=True)
        return date_dir
    
    def save_trends(self, source: str, trends_data: List[Dict[str, Any]], date: Optional[str] = None) -> str:
        """
        Save trend data to local JSON file
        
        Args:
            source: Data source name (e.g., 'google_trends', 'twitter')
            trends_data: List of trend dictionaries
            date: Date string (YYYY-MM-DD), defaults to today
        
        Returns:
            Path to saved file
        """
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")
        
        date_dir = self._get_date_dir(date)
        filepath = date_dir / f"{source}.json"
        
        # Prepare data with metadata
        data = {
            "source": source,
            "date": date,
            "collected_at": datetime.now().isoformat(),
            "count": len(trends_data),
            "trends": trends_data
        }
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Saved {len(trends_data)} trends from {source} to {filepath}")
            return str(filepath)
        
        except Exception as e:
            logger.error(f"Error saving trends to {filepath}: {e}")
            raise
    
    def load_trends(self, source: str, date: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """
        Load trend data from local JSON file
        
        Args:
            source: Data source name
            date: Date string (YYYY-MM-DD), defaults to today
        
        Returns:
            Dictionary containing trend data or None if not found
        """
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")
        
        date_dir = self._get_date_dir(date)
        filepath = date_dir / f"{source}.json"
        
        if not filepath.exists():
            logger.warning(f"Trend file not found: {filepath}")
            return None
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            logger.info(f"Loaded {data.get('count', 0)} trends from {filepath}")
            return data
        
        except Exception as e:
            logger.error(f"Error loading trends from {filepath}: {e}")
            return None
    
    def get_all_dates(self) -> List[str]:
        """Get list of all dates with stored trends"""
        trends_dir = self.base_dir / "trends"
        if not trends_dir.exists():
            return []
        
        dates = [d.name for d in trends_dir.iterdir() if d.is_dir()]
        return sorted(dates, reverse=True)
    
    def get_sources_for_date(self, date: str) -> List[str]:
        """Get list of available sources for a specific date"""
        date_dir = self._get_date_dir(date)
        
        if not date_dir.exists():
            return []
        
        sources = [f.stem for f in date_dir.glob("*.json")]
        return sources
    
    def get_latest_date(self) -> Optional[str]:
        """Get the most recent date with trend data"""
        dates = self.get_all_dates()
        return dates[0] if dates else None
    
    def save_raw_data(self, source: str, data: Any, date: Optional[str] = None) -> str:
        """
        Save raw data (for debugging or analysis)
        
        Args:
            source: Data source name
            data: Raw data to save
            date: Date string (YYYY-MM-DD), defaults to today
        
        Returns:
            Path to saved file
        """
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")
        
        date_dir = self._get_date_dir(date)
        raw_dir = date_dir / "raw"
        raw_dir.mkdir(exist_ok=True)
        
        timestamp = datetime.now().strftime("%H%M%S")
        filepath = raw_dir / f"{source}_{timestamp}.json"
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            logger.debug(f"Saved raw data to {filepath}")
            return str(filepath)
        
        except Exception as e:
            logger.error(f"Error saving raw data to {filepath}: {e}")
            raise
    
    def cleanup_old_data(self, days_to_keep: int = 30) -> int:
        """
        Delete trend data older than specified days
        
        Args:
            days_to_keep: Number of days of data to retain
        
        Returns:
            Number of directories deleted
        """
        from datetime import timedelta
        
        cutoff_date = (datetime.now() - timedelta(days=days_to_keep)).strftime("%Y-%m-%d")
        trends_dir = self.base_dir / "trends"
        
        if not trends_dir.exists():
            return 0
        
        deleted_count = 0
        for date_dir in trends_dir.iterdir():
            if date_dir.is_dir() and date_dir.name < cutoff_date:
                try:
                    import shutil
                    shutil.rmtree(date_dir)
                    deleted_count += 1
                    logger.info(f"Deleted old trend data: {date_dir}")
                except Exception as e:
                    logger.error(f"Error deleting {date_dir}: {e}")
        
        return deleted_count


# Global local storage instance
local_storage = LocalStorage()

