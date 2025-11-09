"""
Reddit collector using Async PRAW for better performance
Collects trending posts from German-speaking subreddits asynchronously
"""
from typing import List, Dict, Any
from datetime import datetime
from loguru import logger
from backend.collectors.base_collector import BaseCollector
from backend.config import settings, is_reddit_configured
import asyncio

try:
    import asyncpraw
    ASYNCPRAW_AVAILABLE = True
except ImportError:
    ASYNCPRAW_AVAILABLE = False
    logger.warning("asyncpraw not available")


class AsyncRedditCollector(BaseCollector):
    """Collects trending topics from Reddit using Async PRAW"""
    
    def __init__(self):
        super().__init__("reddit")
        
        self.subreddits = [
            'de', 'deutschland', 'austria', 'SCHLAND',
            'schweiz', 'Switzerland', 'Wien', 'Munich',
            'Berlin', 'ich_iel', 'FragReddit'
        ]
        
        if not (ASYNCPRAW_AVAILABLE and is_reddit_configured()):
            self.enabled = False
    
    def is_configured(self) -> bool:
        """Check if Reddit API is configured"""
        return ASYNCPRAW_AVAILABLE and is_reddit_configured() and self.enabled
    
    def collect(self) -> List[Dict[str, Any]]:
        """
        Collect trending topics from Reddit (sync wrapper for async method)
        """
        try:
            # Run async collection in event loop
            loop = asyncio.get_event_loop()
            if loop.is_running():
                # If already in async context, create new loop
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
            
            trends = loop.run_until_complete(self._collect_async())
            return trends
        except Exception as e:
            logger.error(f"Error in Reddit collection: {e}")
            return []
    
    async def _collect_async(self) -> List[Dict[str, Any]]:
        """
        Async method to collect trends from multiple subreddits concurrently
        """
        all_trends = []
        
        try:
            # Initialize async Reddit client
            async with asyncpraw.Reddit(
                client_id=settings.REDDIT_CLIENT_ID,
                client_secret=settings.REDDIT_CLIENT_SECRET,
                user_agent=f"{settings.PROJECT_NAME}/1.0",
                username=settings.REDDIT_USERNAME,
                password=settings.REDDIT_PASSWORD
            ) as reddit:
                # Collect from all subreddits concurrently
                tasks = [
                    self._collect_from_subreddit(reddit, subreddit_name)
                    for subreddit_name in self.subreddits
                ]
                
                results = await asyncio.gather(*tasks, return_exceptions=True)
                
                # Flatten results
                for result in results:
                    if isinstance(result, list):
                        all_trends.extend(result)
                    elif isinstance(result, Exception):
                        logger.warning(f"Subreddit collection error: {result}")
                
                logger.info(f"Collected {len(all_trends)} trends from Reddit across {len(self.subreddits)} subreddits")
        
        except Exception as e:
            logger.error(f"Error in async Reddit collection: {e}")
        
        return all_trends
    
    async def _collect_from_subreddit(
        self, 
        reddit: asyncpraw.Reddit, 
        subreddit_name: str
    ) -> List[Dict[str, Any]]:
        """
        Collect trends from a single subreddit
        
        Args:
            reddit: Async Reddit client
            subreddit_name: Name of subreddit
            
        Returns:
            List of trend dictionaries
        """
        trends = []
        
        try:
            subreddit = await reddit.subreddit(subreddit_name)
            
            # Get hot posts (most popular right now)
            post_count = 0
            async for post in subreddit.hot(limit=30):
                post_count += 1
                
                # Only track highly engaged posts
                if post.score > 100 or post.num_comments > 50:
                    trend = self.format_trend(
                        keyword=post.title[:100],  # Truncate long titles
                        country='DE',
                        volume=post.score + post.num_comments,  # Combined engagement
                        metadata={
                            'platform': 'reddit',
                            'type': 'post',
                            'subreddit': subreddit_name,
                            'score': post.score,
                            'comments': post.num_comments,
                            'author': str(post.author) if post.author else 'deleted',
                            'created_utc': datetime.fromtimestamp(post.created_utc).isoformat(),
                            'url': f"https://reddit.com{post.permalink}",
                            'is_self': post.is_self
                        }
                    )
                    trends.append(trend)
            
            logger.debug(f"Processed {post_count} posts from r/{subreddit_name}, found {len(trends)} trends")
        
        except Exception as e:
            logger.warning(f"Error collecting from r/{subreddit_name}: {e}")
        
        return trends


# Global collector instance
reddit_collector = AsyncRedditCollector()

