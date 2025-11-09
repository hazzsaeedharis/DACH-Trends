"""
Google Trends collector for DACH region
Collects trending searches from Germany, Austria, and Switzerland
"""
from typing import List, Dict, Any
from datetime import datetime
from loguru import logger
from backend.collectors.base_collector import BaseCollector
from backend.config import settings

try:
    from pytrends.request import TrendReq
    PYTRENDS_AVAILABLE = True
except ImportError:
    PYTRENDS_AVAILABLE = False
    logger.warning("pytrends not available")


class GoogleTrendsCollector(BaseCollector):
    """Collects trending searches from Google Trends"""
    
    def __init__(self):
        super().__init__("google_trends")
        
        if PYTRENDS_AVAILABLE:
            try:
                self.pytrends = TrendReq(hl='de', tz=60)
                self.countries = settings.DACH_COUNTRIES  # DE, AT, CH
            except Exception as e:
                logger.error(f"Error initializing pytrends: {e}")
                self.enabled = False
        else:
            self.enabled = False
    
    def is_configured(self) -> bool:
        """Google Trends doesn't require API keys"""
        return PYTRENDS_AVAILABLE and self.enabled
    
    def collect(self) -> List[Dict[str, Any]]:
        """Collect trending searches from Google Trends"""
        all_trends = []
        
        for country in self.countries:
            try:
                # Get daily trending searches
                trending_searches = self.pytrends.trending_searches(pn=country)
                
                if trending_searches is not None and not trending_searches.empty:
                    for idx, keyword in enumerate(trending_searches[0].head(20)):
                        trend = self.format_trend(
                            keyword=keyword,
                            country=country,
                            volume=None,  # Google Trends API doesn't provide exact volumes
                            metadata={
                                'rank': idx + 1,
                                'type': 'daily_trending'
                            }
                        )
                        all_trends.append(trend)
                    
                    logger.info(f"Collected {len(trending_searches)} trends from Google Trends ({country})")
                else:
                    logger.warning(f"No trending searches available for {country}")
            
            except Exception as e:
                logger.warning(f"Error collecting Google Trends for {country}: {e}")
                continue
        
        # Skip realtime trends for now (often rate-limited)
        # Can be enabled later if needed
        
        return all_trends
    
    def get_interest_by_region(self, keyword: str) -> Dict[str, Any]:
        """
        Get regional interest data for a keyword
        
        Args:
            keyword: Search keyword
        
        Returns:
            Dictionary with regional interest data
        """
        try:
            self.pytrends.build_payload([keyword], timeframe='now 7-d')
            regional_data = self.pytrends.interest_by_region(resolution='COUNTRY', inc_low_vol=True)
            return regional_data.to_dict()
        except Exception as e:
            logger.error(f"Error getting regional interest for '{keyword}': {e}")
            return {}
    
    def get_related_queries(self, keyword: str) -> Dict[str, Any]:
        """
        Get related queries for a keyword
        
        Args:
            keyword: Search keyword
        
        Returns:
            Dictionary with top and rising related queries
        """
        try:
            self.pytrends.build_payload([keyword], timeframe='now 7-d')
            related_queries = self.pytrends.related_queries()
            return related_queries
        except Exception as e:
            logger.error(f"Error getting related queries for '{keyword}': {e}")
            return {}


# Global collector instance
google_trends_collector = GoogleTrendsCollector()

