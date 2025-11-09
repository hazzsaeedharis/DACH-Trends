"""
Twitter/X collector for trending topics in DACH region
Tracks trending hashtags and viral posts
"""
from typing import List, Dict, Any
from datetime import datetime, timedelta
from loguru import logger
from backend.collectors.base_collector import BaseCollector
from backend.config import settings, is_twitter_configured

try:
    import tweepy
    TWEEPY_AVAILABLE = True
except ImportError:
    TWEEPY_AVAILABLE = False
    logger.warning("tweepy not available")


class TwitterCollector(BaseCollector):
    """Collects trending topics from Twitter/X"""
    
    def __init__(self):
        super().__init__("twitter")
        
        if TWEEPY_AVAILABLE and is_twitter_configured():
            try:
                # Authenticate with Twitter API v2 (for search)
                self.client = tweepy.Client(
                    bearer_token=settings.TWITTER_BEARER_TOKEN,
                    consumer_key=settings.TWITTER_API_KEY,
                    consumer_secret=settings.TWITTER_API_SECRET,
                    access_token=settings.TWITTER_ACCESS_TOKEN,
                    access_token_secret=settings.TWITTER_ACCESS_TOKEN_SECRET,
                    wait_on_rate_limit=False  # Don't block on rate limits
                )
                
                # Also create API v1.1 client for trends (v2 doesn't support trends yet)
                auth = tweepy.OAuth1UserHandler(
                    settings.TWITTER_API_KEY,
                    settings.TWITTER_API_SECRET,
                    settings.TWITTER_ACCESS_TOKEN,
                    settings.TWITTER_ACCESS_TOKEN_SECRET
                )
                self.api_v1 = tweepy.API(auth, wait_on_rate_limit=False)
                
                # WOEID (Where On Earth ID) for DACH countries
                self.woeids = {
                    'DE': 23424829,  # Germany
                    'AT': 23424750,  # Austria
                    'CH': 23424957   # Switzerland
                }
                
            except Exception as e:
                logger.error(f"Error initializing Twitter client: {e}")
                self.enabled = False
        else:
            self.enabled = False
    
    def is_configured(self) -> bool:
        """Check if Twitter API is configured"""
        return TWEEPY_AVAILABLE and is_twitter_configured() and self.enabled
    
    def collect(self) -> List[Dict[str, Any]]:
        """Collect trending topics from Twitter using geo-based trends"""
        all_trends = []
        
        for country, woeid in self.woeids.items():
            try:
                # Use API v1.1 to get actual geo-based trending topics
                trends = self._get_trending_topics_by_location(country, woeid)
                all_trends.extend(trends)
                
                logger.info(f"Collected {len(trends)} real geo-trends from Twitter ({country})")
            
            except Exception as e:
                logger.warning(f"Error collecting Twitter geo-trends for {country}: {e}")
                continue
        
        return all_trends
    
    def _get_trending_topics_by_location(self, country: str, woeid: int) -> List[Dict[str, Any]]:
        """
        Get REAL trending topics for a specific location using Twitter API v1.1
        
        Args:
            country: Country code (DE, AT, CH)
            woeid: Yahoo! Where On Earth ID for the location
        
        Returns:
            List of trend dictionaries with ACTUAL trending topics
        """
        trends = []
        
        try:
            # Get trending topics for this location (REAL TRENDS!)
            trending_data = self.api_v1.get_place_trends(id=woeid)
            
            if not trending_data or len(trending_data) == 0:
                logger.warning(f"No trending data returned for {country} (WOEID: {woeid})")
                return trends
            
            # Extract trends from response
            trend_list = trending_data[0].get('trends', [])
            
            for idx, trend_item in enumerate(trend_list[:20]):  # Top 20 trends
                keyword = trend_item.get('name', '')
                tweet_volume = trend_item.get('tweet_volume')  # Can be None
                url = trend_item.get('url', '')
                
                # Calculate a volume score (use position if tweet_volume not available)
                if tweet_volume and tweet_volume > 0:
                    volume = tweet_volume
                else:
                    # If no tweet volume, assign score based on position (higher = better)
                    volume = max(100 - (idx * 3), 10)  # Top trend gets 100, decreases
                
                trend = self.format_trend(
                    keyword=keyword,
                    country=country,
                    volume=volume,
                    metadata={
                        'platform': 'twitter',
                        'type': 'trending_topic',
                        'trend_rank': idx + 1,
                        'tweet_volume': tweet_volume,
                        'url': f"https://twitter.com/search?q={keyword.replace('#', '%23')}",
                        'promoted': trend_item.get('promoted_content') is not None
                    }
                )
                trends.append(trend)
            
            logger.info(f"Retrieved {len(trends)} real trending topics for {country}")
        
        except tweepy.TooManyRequests:
            logger.warning(f"Rate limit hit for Twitter trends in {country} - will retry later")
        except tweepy.Unauthorized:
            logger.error(f"Twitter API authentication failed - check credentials")
        except Exception as e:
            logger.warning(f"Error fetching Twitter geo-trends for {country}: {e}")
        
        return trends
    
    def get_tweets_by_keyword(self, keyword: str, max_results: int = 100) -> List[Dict[str, Any]]:
        """
        Get recent tweets for a specific keyword
        
        Args:
            keyword: Search keyword or hashtag
            max_results: Maximum number of tweets to retrieve
        
        Returns:
            List of tweet dictionaries
        """
        try:
            tweets = self.client.search_recent_tweets(
                query=f"{keyword} lang:de",
                max_results=min(max_results, 100),
                tweet_fields=['created_at', 'public_metrics', 'lang', 'author_id'],
                expansions=['author_id'],
                user_fields=['username', 'name']
            )
            
            if not tweets.data:
                return []
            
            # Format tweets
            tweet_list = []
            users = {user.id: user for user in tweets.includes.get('users', [])} if tweets.includes else {}
            
            for tweet in tweets.data:
                author = users.get(tweet.author_id)
                
                tweet_data = {
                    'tweet_id': tweet.id,
                    'text': tweet.text,
                    'author': author.username if author else 'unknown',
                    'author_name': author.name if author else 'Unknown',
                    'created_at': tweet.created_at.isoformat() if tweet.created_at else None,
                    'likes': tweet.public_metrics['like_count'],
                    'retweets': tweet.public_metrics['retweet_count'],
                    'engagement': tweet.public_metrics['like_count'] + tweet.public_metrics['retweet_count'],
                    'url': f"https://twitter.com/user/status/{tweet.id}"
                }
                tweet_list.append(tweet_data)
            
            return tweet_list
        
        except Exception as e:
            logger.error(f"Error getting tweets for '{keyword}': {e}")
            return []


# Global collector instance
twitter_collector = TwitterCollector()

