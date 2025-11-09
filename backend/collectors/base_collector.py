"""
Base collector class that all collectors inherit from
Provides consistent interface and common functionality
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Any
from datetime import datetime
from loguru import logger


class BaseCollector(ABC):
    """Abstract base class for all trend collectors"""
    
    def __init__(self, name: str):
        self.name = name
        self.enabled = True
        logger.info(f"{self.name} collector initialized")
    
    @abstractmethod
    def collect(self) -> List[Dict[str, Any]]:
        """
        Collect trend data from the source
        
        Returns:
            List of trend dictionaries with standardized format:
            {
                'keyword': str,
                'volume': int (optional),
                'growth_rate': float (optional),
                'country': str,
                'source': str,
                'date': str (YYYY-MM-DD),
                'metadata': dict
            }
        """
        pass
    
    @abstractmethod
    def is_configured(self) -> bool:
        """Check if the collector is properly configured with API keys"""
        pass
    
    def format_trend(self, **kwargs) -> Dict[str, Any]:
        """
        Format trend data into standardized structure
        
        Args:
            **kwargs: Trend data fields
        
        Returns:
            Standardized trend dictionary
        """
        return {
            'keyword': kwargs.get('keyword', ''),
            'volume': kwargs.get('volume'),
            'growth_rate': kwargs.get('growth_rate'),
            'country': kwargs.get('country', 'DE'),
            'source': self.name,
            'date': kwargs.get('date', datetime.now().strftime("%Y-%m-%d")),
            'category': kwargs.get('category'),
            'metadata': kwargs.get('metadata', {})
        }
    
    def safe_collect(self) -> List[Dict[str, Any]]:
        """
        Safely collect data with error handling
        
        Returns:
            List of trends or empty list if error occurs
        """
        if not self.is_configured():
            logger.warning(f"{self.name} collector not configured - skipping")
            return []
        
        if not self.enabled:
            logger.info(f"{self.name} collector disabled - skipping")
            return []
        
        try:
            logger.info(f"Starting data collection from {self.name}")
            trends = self.collect()
            logger.success(f"Collected {len(trends)} trends from {self.name}")
            return trends
        except Exception as e:
            logger.error(f"Error collecting from {self.name}: {e}", exc_info=True)
            return []

