"""
Reddit collector for trending posts in German-speaking subreddits
Tracks hot posts and rising topics
Supports both API (with password) and web scraping (no password)
"""
from typing import List, Dict, Any
from datetime import datetime
import re
import time
import random
from loguru import logger
from backend.collectors.base_collector import BaseCollector
from backend.config import settings, is_reddit_configured

try:
    import praw
    PRAW_AVAILABLE = True
except ImportError:
    PRAW_AVAILABLE = False
    logger.warning("praw not available")

try:
    import requests
    from bs4 import BeautifulSoup
    SCRAPING_AVAILABLE = True
except ImportError:
    SCRAPING_AVAILABLE = False
    logger.warning("requests/beautifulsoup4 not available for Reddit scraping")


class RedditCollector(BaseCollector):
    """Collects trending topics from Reddit"""
    
    def __init__(self):
        super().__init__("reddit")
        
        # Check if password is set (for API access)
        has_password = (
            hasattr(settings, 'REDDIT_PASSWORD') and 
            settings.REDDIT_PASSWORD and 
            settings.REDDIT_PASSWORD != "your_reddit_password_here"
        )
        
        # German-speaking and DACH-related subreddits
        self.subreddits = [
            'de',  # Germany
            'deutschland',
            'austria',
            'SCHLAND',
            'schweiz',
            'Switzerland',
            'Wien',
            'Munich',
            'Berlin',
            'ich_iel',  # German memes
            'FragReddit'
        ]
        
        # User-Agents for web scraping
        self.user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        ]
        
        if has_password and PRAW_AVAILABLE and is_reddit_configured():
            # Method 1: Use API with password
            try:
                self.reddit = praw.Reddit(
                    client_id=settings.REDDIT_CLIENT_ID,
                    client_secret=settings.REDDIT_CLIENT_SECRET,
                    user_agent=f"{settings.PROJECT_NAME}/1.0",
                    username=settings.REDDIT_USERNAME,
                    password=settings.REDDIT_PASSWORD
                )
                logger.info(f"✓ Reddit authenticated as u/{settings.REDDIT_USERNAME} (API mode)")
                self.use_api = True
            except Exception as e:
                logger.warning(f"Reddit API failed, falling back to web scraping: {e}")
                self.use_api = False
        elif SCRAPING_AVAILABLE:
            # Method 2: Use web scraping (no password needed!)
            logger.info("✓ Reddit using WEB SCRAPING mode (no password required - perfect for Google Auth!)")
            self.use_api = False
        else:
            logger.error("Reddit collector disabled - neither API nor scraping available")
            self.enabled = False
    
    def is_configured(self) -> bool:
        """Check if Reddit API is configured"""
        return PRAW_AVAILABLE and is_reddit_configured() and self.enabled
    
    def collect(self) -> List[Dict[str, Any]]:
        """Collect trending topics from Reddit (API or web scraping)"""
        if self.use_api:
            return self._collect_via_api()
        else:
            return self._collect_via_scraping()
    
    def _collect_via_api(self) -> List[Dict[str, Any]]:
        """Collect using Reddit API (requires password)"""
        all_trends = []
        keyword_counts = {}
        
        for subreddit_name in self.subreddits:
            try:
                subreddit = self.reddit.subreddit(subreddit_name)
                
                # Get hot posts
                for post in subreddit.hot(limit=50):
                    # Extract keywords from title
                    words = post.title.lower().split()
                    for word in words:
                        if len(word) > 3:  # Only meaningful words
                            keyword_counts[word] = keyword_counts.get(word, 0) + 1
                    
                    # Track highly engaged posts as trends
                    if post.score > 100 or post.num_comments > 50:
                        trend = self.format_trend(
                            keyword=post.title[:100],  # Truncate long titles
                            country='DE',
                            volume=post.score,
                            metadata={
                                'platform': 'reddit',
                                'subreddit': subreddit_name,
                                'post_id': post.id,
                                'url': f"https://reddit.com{post.permalink}",
                                'comments': post.num_comments,
                                'score': post.score,
                                'upvote_ratio': post.upvote_ratio,
                                'created_utc': post.created_utc
                            }
                        )
                        all_trends.append(trend)
                
                logger.info(f"Collected trends from r/{subreddit_name}")
            
            except Exception as e:
                logger.error(f"Error collecting from r/{subreddit_name}: {e}")
                continue
        
        # Add top keywords as trends
        for keyword, count in sorted(keyword_counts.items(), key=lambda x: x[1], reverse=True)[:30]:
            if count >= 3:  # Minimum threshold
                trend = self.format_trend(
                    keyword=keyword,
                    country='DE',
                    volume=count,
                    metadata={
                        'platform': 'reddit',
                        'type': 'keyword_aggregate'
                    }
                )
                all_trends.append(trend)
        
        return all_trends
    
    def _collect_via_scraping(self) -> List[Dict[str, Any]]:
        """
        Collect using web scraping (NO password needed!)
        Perfect for Google Auth users
        """
        all_trends = []
        
        for idx, subreddit_name in enumerate(self.subreddits[:5]):  # Limit to avoid rate limiting
            try:
                # Random delay (2-5 seconds)
                if idx > 0:
                    time.sleep(random.uniform(2, 5))
                
                # Rotate User-Agent
                headers = {
                    'User-Agent': random.choice(self.user_agents),
                    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
                    'Accept-Language': 'en-US,en;q=0.5',
                    'Accept-Encoding': 'gzip, deflate',
                    'Connection': 'keep-alive',
                }
                
                # Scrape subreddit hot page (public, no auth)
                url = f"https://old.reddit.com/r/{subreddit_name}/hot.json"
                
                response = requests.get(
                    url,
                    headers=headers,
                    timeout=15
                )
                
                if response.status_code == 200:
                    data = response.json()
                    posts = data.get('data', {}).get('children', [])
                    
                    for post_data in posts[:20]:  # Top 20 hot posts
                        post = post_data.get('data', {})
                        
                        title = post.get('title', '')
                        score = post.get('score', 0)
                        num_comments = post.get('num_comments', 0)
                        post_id = post.get('id', '')
                        permalink = post.get('permalink', '')
                        
                        # Only track posts with significant engagement
                        if score > 50 or num_comments > 20:
                            trend = self.format_trend(
                                keyword=title[:100],
                                country='DE',
                                volume=score,
                                metadata={
                                    'platform': 'reddit',
                                    'subreddit': subreddit_name,
                                    'post_id': post_id,
                                    'url': f"https://reddit.com{permalink}",
                                    'comments': num_comments,
                                    'score': score,
                                    'source': 'web_scrape'
                                }
                            )
                            all_trends.append(trend)
                    
                    logger.info(f"Scraped {len(posts)} posts from r/{subreddit_name}")
                
                elif response.status_code == 429:
                    logger.warning("Reddit rate limit hit - stopping collection")
                    break
                else:
                    logger.debug(f"Reddit returned status {response.status_code} for r/{subreddit_name}")
            
            except Exception as e:
                logger.debug(f"Error scraping r/{subreddit_name}: {e}")
                continue
        
        logger.info(f"Collected {len(all_trends)} Reddit trends via web scraping")
        return all_trends
    
    def get_posts_by_keyword(self, keyword: str, limit: int = 50) -> List[Dict[str, Any]]:
        """
        Search Reddit for posts containing a keyword
        
        Args:
            keyword: Search keyword
            limit: Maximum number of posts
        
        Returns:
            List of post dictionaries
        """
        try:
            posts = []
            
            # Search across all DACH subreddits
            for subreddit_name in self.subreddits:
                try:
                    subreddit = self.reddit.subreddit(subreddit_name)
                    
                    for post in subreddit.search(keyword, limit=limit // len(self.subreddits)):
                        post_data = {
                            'post_id': post.id,
                            'title': post.title,
                            'subreddit': subreddit_name,
                            'author': str(post.author),
                            'score': post.score,
                            'upvote_ratio': post.upvote_ratio,
                            'num_comments': post.num_comments,
                            'created_utc': post.created_utc,
                            'url': f"https://reddit.com{post.permalink}",
                            'selftext': post.selftext[:500] if post.selftext else ''
                        }
                        posts.append(post_data)
                
                except Exception as e:
                    logger.warning(f"Error searching r/{subreddit_name} for '{keyword}': {e}")
                    continue
            
            return sorted(posts, key=lambda x: x['score'], reverse=True)
        
        except Exception as e:
            logger.error(f"Error searching Reddit for '{keyword}': {e}")
            return []


# Global collector instance
reddit_collector = RedditCollector()

