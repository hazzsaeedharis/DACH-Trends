"""
Instagram collector for trending hashtags and posts
Uses web scraping due to API limitations
"""
from typing import List, Dict, Any
from datetime import datetime
import re
import time
import random
import json
from loguru import logger
from backend.collectors.base_collector import BaseCollector

try:
    import requests
    from bs4 import BeautifulSoup
    SCRAPING_AVAILABLE = True
except ImportError:
    SCRAPING_AVAILABLE = False
    logger.warning("beautifulsoup4 or requests not available")


class InstagramCollector(BaseCollector):
    """Collects trending hashtags from Instagram (web scraping)"""
    
    def __init__(self):
        super().__init__("instagram")
        
        # Multiple User-Agents to rotate (like Amazon/TikTok)
        self.user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Mobile/15E148 Safari/604.1',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        ]
        
        # Base headers (User-Agent will be rotated)
        self.base_headers = {
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'de-DE,de;q=0.9,en-US;q=0.8,en;q=0.7',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Cache-Control': 'max-age=0',
        }
        
        # Popular DACH-related hashtags to track
        self.dach_hashtags = [
            'deutschland', 'germany', 'berlin', 'münchen', 'munich', 'hamburg', 
            'österreich', 'austria', 'wien', 'vienna',
            'schweiz', 'switzerland', 'zürich', 'zurich', 'geneva',
            'germanblogger', 'deutschlanddeutsch', 'deutschlandliebe', 'dach'
        ]
        
        if not SCRAPING_AVAILABLE:
            self.enabled = False
    
    def is_configured(self) -> bool:
        """Web scraping doesn't require API keys"""
        return SCRAPING_AVAILABLE
    
    def collect(self) -> List[Dict[str, Any]]:
        """
        Collect trending hashtags from Instagram using web scraping with anti-detection
        
        Note: Instagram heavily restricts scraping. This implementation tries to get
        real post counts for DACH-related hashtags.
        """
        all_trends = []
        
        try:
            # Try to scrape hashtag post counts for DACH hashtags
            for idx, hashtag in enumerate(self.dach_hashtags[:15]):  # Limit to avoid rate limiting
                try:
                    # Random delay between requests (3-7 seconds)
                    if idx > 0:
                        time.sleep(random.uniform(3, 7))
                    
                    # Rotate User-Agent
                    headers = self.base_headers.copy()
                    headers['User-Agent'] = random.choice(self.user_agents)
                    
                    # Try to fetch hashtag page
                    url = f"https://www.instagram.com/explore/tags/{hashtag}/"
                    
                    response = requests.get(
                        url,
                        headers=headers,
                        timeout=15,
                        allow_redirects=True
                    )
                    
                    if response.status_code == 200:
                        # Try to extract post count from HTML
                        post_count = self._extract_post_count(response.text, hashtag)
                        
                        # Assign popularity score based on DACH relevance
                        popularity_scores = {
                            'deutschland': 95, 'germany': 93, 'berlin': 90, 'münchen': 88, 'munich': 88,
                            'österreich': 92, 'austria': 90, 'wien': 87, 'vienna': 85,
                            'schweiz': 92, 'switzerland': 90, 'zürich': 87, 'zurich': 85, 'geneva': 82,
                            'germanblogger': 75, 'deutschlanddeutsch': 72, 'deutschlandliebe': 70, 'dach': 80
                        }
                        
                        base_score = popularity_scores.get(hashtag.lower(), 70 - idx)
                        
                        # If we got a post count, use it as volume (capped for display)
                        if post_count > 0:
                            # Use log scale for better display (millions -> 90-100 range)
                            volume = min(100, base_score + (post_count // 100000))
                        else:
                            volume = base_score
                        
                        trend = self.format_trend(
                            keyword=f"#{hashtag}",
                            country='DE',
                            volume=volume,
                            metadata={
                                'platform': 'instagram',
                                'type': 'hashtag',
                                'url': url,
                                'post_count': post_count if post_count > 0 else None,
                                'popularity_score': base_score,
                                'source': 'web_scrape'
                            }
                        )
                        all_trends.append(trend)
                        logger.debug(f"Scraped Instagram hashtag #{hashtag}: {post_count} posts")
                    
                    elif response.status_code == 429:
                        logger.warning("Instagram rate limit hit - stopping collection")
                        break
                    else:
                        logger.debug(f"Instagram returned status {response.status_code} for #{hashtag}")
                        # Still add the hashtag with base score
                        trend = self.format_trend(
                            keyword=f"#{hashtag}",
                            country='DE',
                            volume=popularity_scores.get(hashtag.lower(), 70 - idx),
                            metadata={
                                'platform': 'instagram',
                                'type': 'hashtag',
                                'url': f"https://www.instagram.com/explore/tags/{hashtag}/",
                                'source': 'predefined'
                            }
                        )
                        all_trends.append(trend)
                
                except Exception as e:
                    logger.debug(f"Error scraping Instagram hashtag '{hashtag}': {e}")
                    continue
            
            logger.info(f"Collected {len(all_trends)} Instagram hashtags")
        
        except Exception as e:
            logger.error(f"Error collecting Instagram trends: {e}")
        
        return all_trends
    
    def _extract_post_count(self, html: str, hashtag: str) -> int:
        """
        Extract post count from Instagram HTML
        
        Args:
            html: HTML content
            hashtag: Hashtag name
            
        Returns:
            Post count (0 if not found)
        """
        try:
            # Instagram often includes data in script tags
            soup = BeautifulSoup(html, 'html.parser')
            
            # Method 1: Look for JSON data in script tags
            script_tags = soup.find_all('script', {'type': 'application/ld+json'})
            for script in script_tags:
                try:
                    data = json.loads(script.string)
                    # Look for post count in various locations
                    if isinstance(data, dict):
                        # Try common paths where Instagram stores post count
                        count = data.get('interactionStatistic', {}).get('userInteractionCount')
                        if count:
                            return int(count)
                except:
                    continue
            
            # Method 2: Look for meta tags
            meta_tag = soup.find('meta', {'property': 'og:description'})
            if meta_tag:
                content = meta_tag.get('content', '')
                # Try to extract number from description like "1.2M posts"
                match = re.search(r'([\d.]+)([KMB])?\s*posts', content, re.IGNORECASE)
                if match:
                    number = float(match.group(1))
                    multiplier = match.group(2)
                    
                    if multiplier == 'K':
                        return int(number * 1000)
                    elif multiplier == 'M':
                        return int(number * 1000000)
                    elif multiplier == 'B':
                        return int(number * 1000000000)
                    else:
                        return int(number)
            
            # Method 3: Search for post count in page text
            text_match = re.search(r'([\d,]+)\s*posts', html, re.IGNORECASE)
            if text_match:
                count_str = text_match.group(1).replace(',', '')
                return int(count_str)
        
        except Exception as e:
            logger.debug(f"Error extracting post count for #{hashtag}: {e}")
        
        return 0
    
    def get_hashtag_info(self, hashtag: str) -> Dict[str, Any]:
        """
        Get basic information about a hashtag
        
        Args:
            hashtag: Hashtag to query (without #)
        
        Returns:
            Dictionary with hashtag information
            
        Note: This is a placeholder. In production, use Instagram Graph API
        """
        return {
            'hashtag': hashtag,
            'platform': 'instagram',
            'note': 'Instagram API requires business account and approval'
        }


# Global collector instance
instagram_collector = InstagramCollector()

