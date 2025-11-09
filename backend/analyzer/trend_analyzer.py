"""
Trend analyzer using Groq AI for intelligent categorization
Detects spike events and correlates trends across platforms
"""
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from collections import defaultdict
from loguru import logger
from backend.config import settings, is_groq_configured

try:
    from groq import Groq
    GROQ_AVAILABLE = True
except ImportError:
    GROQ_AVAILABLE = False
    logger.warning("groq not available")


class TrendAnalyzer:
    """Analyzes and categorizes trends using AI"""
    
    # Enhanced industry categories with subcategories
    INDUSTRIES = [
        "Consumer Electronics", "Software & Apps", "Books & Literature",
        "Food & Beverage", "Fashion & Apparel", "Beauty & Cosmetics",
        "Entertainment & Media", "Music & Audio", "Movies & TV",
        "Sports & Fitness", "Travel & Tourism", "Automotive",
        "Finance & Business", "Health & Wellness", "Home & Garden",
        "Education", "Gaming & Esports", "Toys & Hobbies",
        "Pets & Animals", "Art & Crafts", "Other"
    ]
    
    def __init__(self):
        self.enabled = GROQ_AVAILABLE and is_groq_configured()
        
        if self.enabled:
            try:
                self.client = Groq(api_key=settings.GROQ_API_KEY)
                self.model = settings.GROQ_MODEL
                logger.info(f"TrendAnalyzer initialized with model: {self.model}")
            except Exception as e:
                logger.error(f"Error initializing Groq client: {e}")
                self.enabled = False
        else:
            logger.warning("TrendAnalyzer disabled - Groq not configured")
    
    def categorize_trend(self, keyword: str, metadata: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Categorize a trend into an industry using AI with enhanced context
        
        Args:
            keyword: Trend keyword or phrase
            metadata: Additional context about the trend
        
        Returns:
            Dictionary with industry, confidence score, and explanation
        """
        if not self.enabled:
            return self._fallback_categorization(keyword)
        
        try:
            # Prepare rich context
            context = f"Keyword: {keyword}"
            if metadata:
                platform = metadata.get('platform', '')
                category = metadata.get('category', '')
                price = metadata.get('price')
                rank = metadata.get('rank')
                
                if platform:
                    context += f"\nPlatform: {platform}"
                if category:
                    context += f"\nCategory: {category}"
                if price:
                    context += f"\nPrice: €{price}"
                if rank:
                    context += f"\nRank: #{rank}"
            
            # Enhanced prompt with explanation
            prompt = f"""Analyze this trending item and categorize it into the MOST SPECIFIC industry from this list:
{', '.join(self.INDUSTRIES)}

{context}

Respond in this exact format:
Industry: [industry name]
Reason: [brief 1-sentence explanation of why this category fits]"""
            
            # Call Groq API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert trend analyst for the DACH region (Germany, Austria, Switzerland). Categorize products and trends accurately."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=150
            )
            
            result = response.choices[0].message.content.strip()
            
            # Parse response
            industry = "Other"
            explanation = ""
            
            for line in result.split('\n'):
                if line.startswith('Industry:'):
                    industry = line.replace('Industry:', '').strip()
                elif line.startswith('Reason:'):
                    explanation = line.replace('Reason:', '').strip()
            
            # Validate industry
            if industry not in self.INDUSTRIES:
                # Try to match partial
                for ind in self.INDUSTRIES:
                    if ind.lower() in industry.lower() or industry.lower() in ind.lower():
                        industry = ind
                        break
                else:
                    industry = "Other"
            
            return {
                'industry': industry,
                'confidence': 0.85,
                'method': 'ai',
                'explanation': explanation
            }
        
        except Exception as e:
            logger.error(f"Error categorizing with Groq: {e}")
            return self._fallback_categorization(keyword)
    
    def _fallback_categorization(self, keyword: str) -> Dict[str, Any]:
        """
        Fallback keyword-based categorization when AI is unavailable
        
        Args:
            keyword: Trend keyword
        
        Returns:
            Dictionary with industry and confidence
        """
        keyword_lower = keyword.lower()
        
        # Enhanced keyword matching with new categories
        if any(word in keyword_lower for word in ['iphone', 'battery', 'charger', 'phone', 'electronics', 'airtag', 'headphones']):
            return {'industry': 'Consumer Electronics', 'confidence': 0.6, 'method': 'keyword'}
        elif any(word in keyword_lower for word in ['book', 'roman', 'novel', 'author', 'literature', 'bestseller']):
            return {'industry': 'Books & Literature', 'confidence': 0.6, 'method': 'keyword'}
        elif any(word in keyword_lower for word in ['software', 'app', 'ai', 'computer', 'digital']):
            return {'industry': 'Software & Apps', 'confidence': 0.6, 'method': 'keyword'}
        elif any(word in keyword_lower for word in ['food', 'recipe', 'restaurant', 'chocolate', 'coffee', 'drink']):
            return {'industry': 'Food & Beverage', 'confidence': 0.6, 'method': 'keyword'}
        elif any(word in keyword_lower for word in ['fashion', 'style', 'clothing', 'apparel', 'dress', 'shoes']):
            return {'industry': 'Fashion & Apparel', 'confidence': 0.6, 'method': 'keyword'}
        elif any(word in keyword_lower for word in ['beauty', 'makeup', 'cosmetics', 'skincare']):
            return {'industry': 'Beauty & Cosmetics', 'confidence': 0.6, 'method': 'keyword'}
        elif any(word in keyword_lower for word in ['movie', 'series', 'film', 'netflix', 'tv', 'show']):
            return {'industry': 'Movies & TV', 'confidence': 0.6, 'method': 'keyword'}
        elif any(word in keyword_lower for word in ['music', 'song', 'album', 'artist', 'audio', 'podcast']):
            return {'industry': 'Music & Audio', 'confidence': 0.6, 'method': 'keyword'}
        elif any(word in keyword_lower for word in ['sport', 'fitness', 'gym', 'football', 'soccer', 'athletic']):
            return {'industry': 'Sports & Fitness', 'confidence': 0.6, 'method': 'keyword'}
        elif any(word in keyword_lower for word in ['travel', 'hotel', 'vacation', 'tourist', 'flight']):
            return {'industry': 'Travel & Tourism', 'confidence': 0.6, 'method': 'keyword'}
        elif any(word in keyword_lower for word in ['car', 'auto', 'vehicle', 'automotive']):
            return {'industry': 'Automotive', 'confidence': 0.6, 'method': 'keyword'}
        elif any(word in keyword_lower for word in ['finance', 'money', 'bank', 'stock', 'business', 'investment']):
            return {'industry': 'Finance & Business', 'confidence': 0.6, 'method': 'keyword'}
        elif any(word in keyword_lower for word in ['health', 'medical', 'wellness', 'healthcare']):
            return {'industry': 'Health & Wellness', 'confidence': 0.6, 'method': 'keyword'}
        elif any(word in keyword_lower for word in ['game', 'gaming', 'playstation', 'xbox', 'nintendo', 'esports']):
            return {'industry': 'Gaming & Esports', 'confidence': 0.6, 'method': 'keyword'}
        elif any(word in keyword_lower for word in ['toy', 'kids', 'children', 'hobby', 'puzzle']):
            return {'industry': 'Toys & Hobbies', 'confidence': 0.6, 'method': 'keyword'}
        elif any(word in keyword_lower for word in ['pet', 'dog', 'cat', 'animal']):
            return {'industry': 'Pets & Animals', 'confidence': 0.6, 'method': 'keyword'}
        else:
            return {'industry': 'Other', 'confidence': 0.4, 'method': 'keyword'}
    
    def detect_spikes(self, trends: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Detect spike events - trends appearing across multiple platforms
        
        Args:
            trends: List of trend dictionaries from all sources
        
        Returns:
            List of spike event dictionaries
        """
        # Group trends by keyword (case-insensitive, normalized)
        keyword_groups = defaultdict(list)
        
        for trend in trends:
            keyword = trend.get('keyword', '').lower().strip()
            if len(keyword) < 3:  # Skip very short keywords
                continue
            
            # Normalize hashtags
            keyword = keyword.replace('#', '')
            
            keyword_groups[keyword].append(trend)
        
        # Detect spikes - keywords appearing in multiple sources
        spikes = []
        
        for keyword, occurrences in keyword_groups.items():
            # Count unique platforms
            platforms = set(t.get('source') for t in occurrences)
            
            # Spike if appearing in 2+ platforms
            if len(platforms) >= 2:
                # Calculate spike score
                total_volume = sum(t.get('volume', 0) for t in occurrences if t.get('volume'))
                spike_score = len(platforms) * 10 + (total_volume / 1000 if total_volume else 0)
                
                spike = {
                    'keyword': keyword,
                    'platforms': list(platforms),
                    'platform_count': len(platforms),
                    'occurrence_count': len(occurrences),
                    'total_volume': total_volume,
                    'spike_score': spike_score,
                    'detected_at': datetime.now().strftime("%Y-%m-%d"),
                    'trends': occurrences
                }
                
                spikes.append(spike)
        
        # Sort by spike score
        spikes.sort(key=lambda x: x['spike_score'], reverse=True)
        
        logger.info(f"Detected {len(spikes)} spike events")
        return spikes
    
    def generate_spike_description(self, spike: Dict[str, Any]) -> str:
        """
        Generate a description for a spike event using AI with REAL CONTENT ANALYSIS
        
        Args:
            spike: Spike event dictionary with trends data
        
        Returns:
            Human-readable description based on actual content
        """
        if not self.enabled:
            return self._generate_basic_description(spike)
        
        try:
            keyword = spike['keyword']
            platforms = spike['platforms']
            trends = spike.get('trends', [])
            
            # Extract REAL content from the actual trends
            real_content = []
            for trend in trends[:5]:  # Analyze top 5 occurrences
                metadata = trend.get('metadata', {})
                
                # Get actual content based on source
                if trend.get('source') == 'amazon':
                    # Amazon: product title + category
                    title = trend.get('keyword', '')
                    category = metadata.get('category', '')
                    price = metadata.get('price')
                    rank = metadata.get('rank')
                    real_content.append(f"Amazon Best Seller: '{title}' in {category} (Rank #{rank}, €{price})")
                
                elif trend.get('source') == 'instagram':
                    # Instagram: hashtag + post count
                    hashtag = trend.get('keyword', '')
                    post_count = metadata.get('post_count') or 0
                    if post_count and post_count > 0:
                        real_content.append(f"Instagram hashtag {hashtag} with {post_count:,} posts")
                    else:
                        real_content.append(f"Instagram hashtag {hashtag} (popular in DACH region)")
                
                elif trend.get('source') == 'tiktok':
                    # TikTok: hashtag + view count
                    hashtag = trend.get('keyword', '')
                    views = metadata.get('view_count') or 0
                    if views and views > 0:
                        real_content.append(f"TikTok hashtag {hashtag} with {views:,} views")
                    else:
                        real_content.append(f"TikTok trending hashtag {hashtag}")
                
                elif trend.get('source') == 'reddit':
                    # Reddit: actual post title + engagement
                    post_title = trend.get('keyword', '')
                    subreddit = metadata.get('subreddit', '')
                    score = metadata.get('score', 0)
                    comments = metadata.get('comments', 0)
                    real_content.append(f"Reddit r/{subreddit}: '{post_title}' ({score} upvotes, {comments} comments)")
            
            if not real_content:
                return self._generate_basic_description(spike)
            
            # Enhanced prompt with REAL CONTENT
            content_summary = "\n".join(real_content)
            
            prompt = f"""Analyze this REAL trending data and explain why "{keyword}" is spiking:

ACTUAL DATA FROM PLATFORMS:
{content_summary}

Based on this REAL data, provide a 2-3 sentence explanation of:
1. What this trend is (be specific based on the data)
2. Why it's trending NOW across {', '.join(platforms)}

Be factual and specific - reference the actual data provided."""
            
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a data analyst explaining trends based on REAL evidence. Only state facts from the provided data, no speculation."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,  # Lower temperature for factual analysis
                max_tokens=200
            )
            
            description = response.choices[0].message.content.strip()
            return description
        
        except Exception as e:
            logger.error(f"Error generating description: {e}")
            return self._generate_basic_description(spike)
    
    def _generate_basic_description(self, spike: Dict[str, Any]) -> str:
        """Generate basic description without AI"""
        keyword = spike['keyword']
        platform_count = spike['platform_count']
        
        return f"'{keyword}' is trending across {platform_count} platforms, indicating a potential viral moment."
    
    def analyze_trend_batch(self, trends: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Analyze a batch of trends - categorize and detect spikes
        
        Args:
            trends: List of trend dictionaries
        
        Returns:
            Enhanced trends with industry categorization
        """
        enhanced_trends = []
        
        for trend in trends:
            keyword = trend.get('keyword', '')
            metadata = trend.get('metadata', {})
            
            # Categorize
            categorization = self.categorize_trend(keyword, metadata)
            
            # Add industry to trend
            trend['industry'] = categorization['industry']
            trend['category_confidence'] = categorization['confidence']
            
            enhanced_trends.append(trend)
        
        logger.info(f"Analyzed {len(enhanced_trends)} trends")
        return enhanced_trends
    
    def correlate_trends(self, trends: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Find correlations and patterns across trends
        
        Args:
            trends: List of trend dictionaries
        
        Returns:
            Dictionary with correlation insights
        """
        # Group by industry
        by_industry = defaultdict(list)
        by_platform = defaultdict(list)
        
        for trend in trends:
            industry = trend.get('industry', 'Other')
            platform = trend.get('source', 'unknown')
            
            by_industry[industry].append(trend)
            by_platform[platform].append(trend)
        
        return {
            'total_trends': len(trends),
            'industries': {k: len(v) for k, v in by_industry.items()},
            'platforms': {k: len(v) for k, v in by_platform.items()},
            'top_industry': max(by_industry.items(), key=lambda x: len(x[1]))[0] if by_industry else None
        }


# Global analyzer instance
trend_analyzer = TrendAnalyzer()

