"""
Amazon Best Sellers collector for DACH region
Scrapes Amazon.de Best Sellers and Movers & Shakers
"""
from typing import List, Dict, Any
import re
import random
import time
from datetime import datetime
from loguru import logger
from backend.collectors.base_collector import BaseCollector

try:
    import requests
    from bs4 import BeautifulSoup
    SCRAPING_AVAILABLE = True
except ImportError:
    SCRAPING_AVAILABLE = False
    logger.warning("beautifulsoup4 or requests not available")


class AmazonCollector(BaseCollector):
    """Collects Best Sellers data from Amazon.de"""
    
    def __init__(self):
        super().__init__("amazon")
        
        if SCRAPING_AVAILABLE:
            self.base_url = "https://www.amazon.de"
            
            # Multiple User-Agents to rotate
            self.user_agents = [
                'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0',
                'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            ]
            
            self.base_headers = {
                'Accept-Language': 'de-DE,de;q=0.9,en-US;q=0.8,en;q=0.7',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
                'Accept-Encoding': 'gzip, deflate, br',
                'Connection': 'keep-alive',
                'Upgrade-Insecure-Requests': '1',
                'Sec-Fetch-Dest': 'document',
                'Sec-Fetch-Mode': 'navigate',
                'Sec-Fetch-Site': 'none',
                'Cache-Control': 'max-age=0',
            }
            
            # Popular categories to track
            self.categories = {
                'electronics': 'gp/bestsellers/ce-de',
                'books': 'gp/bestsellers/books',
                'home': 'gp/bestsellers/kitchen',
                'fashion': 'gp/bestsellers/fashion',
                'toys': 'gp/bestsellers/toys',
                'sports': 'gp/bestsellers/sports'
            }
        else:
            self.enabled = False
    
    def is_configured(self) -> bool:
        """Amazon scraping doesn't require API keys"""
        return SCRAPING_AVAILABLE
    
    def collect(self) -> List[Dict[str, Any]]:
        """Collect best sellers from Amazon.de"""
        all_trends = []
        
        for category_name, category_url in list(self.categories.items())[:3]:  # Limit to 3 categories
            try:
                products = self._scrape_best_sellers(category_name, category_url)
                
                for product in products[:10]:  # Top 10 per category
                    # Use rank as volume (lower rank = better)
                    # Convert to "popularity score" (100 - rank for better display)
                    popularity = max(0, 100 - product.get('rank', 100))
                    
                    trend = self.format_trend(
                        keyword=product['title'],
                        country='DE',
                        volume=popularity,  # Popularity score based on rank
                        metadata={
                            'platform': 'amazon',
                            'category': category_name,
                            'asin': product.get('asin'),
                            'rank': product.get('rank'),  # Actual rank
                            'price': product.get('price'),
                            'rating': product.get('rating'),
                            'url': product.get('url') or f"https://www.amazon.de/dp/{product.get('asin')}" if product.get('asin') else None
                        }
                    )
                    all_trends.append(trend)
                
                logger.info(f"Collected {len(products)} products from Amazon {category_name}")
            
            except Exception as e:
                logger.error(f"Error scraping Amazon category '{category_name}': {e}")
                continue
        
        return all_trends
    
    def _scrape_best_sellers(self, category_name: str, category_url: str) -> List[Dict[str, Any]]:
        """
        Scrape best sellers for a category with improved anti-detection
        
        Args:
            category_name: Category name
            category_url: Category URL path
        
        Returns:
            List of product dictionaries
        """
        products = []
        url = f"{self.base_url}/{category_url}"
        
        # Random delay to avoid detection (2-5 seconds)
        time.sleep(random.uniform(2, 5))
        
        try:
            # Rotate User-Agent
            headers = self.base_headers.copy()
            headers['User-Agent'] = random.choice(self.user_agents)
            
            response = requests.get(url, headers=headers, timeout=15)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Multiple selectors to handle different Amazon layouts
            product_items = (
                soup.select('.zg-grid-general-faceout') or
                soup.select('div[data-asin]') or
                soup.select('.s-result-item[data-asin]') or
                soup.select('#gridItemRoot') or
                []
            )
            
            if not product_items:
                logger.warning(f"No products found for {category_name} - Amazon may have changed layout")
                return products
            
            for idx, item in enumerate(product_items[:20], 1):
                try:
                    # Multiple title selectors (Amazon changes these frequently)
                    title = None
                    title_selectors = [
                        '.p13n-sc-truncate',
                        'a.a-link-normal span',
                        'h2 a span',
                        '.a-size-mini.a-spacing-none.a-color-base.s-line-clamp-2',
                        'img[alt]'  # Fallback to image alt text
                    ]
                    
                    for selector in title_selectors:
                        title_elem = item.select_one(selector)
                        if title_elem:
                            if selector == 'img[alt]':
                                title = title_elem.get('alt', '').strip()
                            else:
                                title = title_elem.get_text(strip=True)
                            if title and title != '':
                                break
                    
                    if not title:
                        title = 'Unknown Product'
                    
                    # Extract ASIN - multiple methods
                    asin = None
                    product_url = None
                    
                    # Method 1: From data-asin attribute
                    asin = item.get('data-asin')
                    
                    # Method 2: From link href
                    if not asin:
                        link_elem = item.select_one('a[href*="/dp/"]')
                        if link_elem:
                            href = link_elem.get('href', '')
                            asin_match = re.search(r'/dp/([A-Z0-9]{10})', href)
                            if asin_match:
                                asin = asin_match.group(1)
                    
                    if asin:
                        product_url = f"{self.base_url}/dp/{asin}"
                    
                    # Extract price - multiple selectors
                    price = None
                    price_selectors = [
                        '.p13n-sc-price',
                        '.a-price-whole',
                        'span.a-price > span.a-offscreen',
                        '.a-price .a-price-whole'
                    ]
                    
                    for selector in price_selectors:
                        price_elem = item.select_one(selector)
                        if price_elem:
                            price_text = price_elem.get_text(strip=True)
                            if selector == 'span.a-price > span.a-offscreen':
                                # This selector returns full price like "€19.99"
                                price = self._extract_price(price_text)
                            else:
                                price = self._extract_price(price_text)
                            if price:
                                break
                    
                    # Extract rating
                    rating = None
                    rating_elem = item.select_one('.a-icon-alt')
                    if rating_elem:
                        rating_text = rating_elem.get_text(strip=True)
                        rating = self._extract_rating(rating_text)
                    
                    product = {
                        'title': title[:200],  # Truncate long titles
                        'rank': idx,
                        'asin': asin,
                        'price': price,
                        'rating': rating,
                        'url': product_url,
                        'category': category_name
                    }
                    
                    products.append(product)
                    logger.debug(f"Scraped: {title[:50]} (Rank #{idx})")
                
                except Exception as e:
                    logger.debug(f"Error parsing product item #{idx}: {e}")
                    continue
            
            logger.info(f"Successfully scraped {len(products)} products from {category_name}")
        
        except requests.RequestException as e:
            logger.error(f"Error fetching Amazon page '{url}': {e}")
        except Exception as e:
            logger.error(f"Error parsing Amazon page: {e}")
        
        return products
    
    def _extract_price(self, price_text: str) -> float:
        """Extract numeric price from text"""
        try:
            # Remove currency symbols and convert to float
            price_clean = re.sub(r'[^\d,.]', '', price_text)
            price_clean = price_clean.replace(',', '.')
            return float(price_clean)
        except:
            return None
    
    def _extract_rating(self, rating_text: str) -> float:
        """Extract numeric rating from text"""
        try:
            # Extract first number (usually the rating)
            match = re.search(r'(\d+[.,]\d+)', rating_text)
            if match:
                rating = match.group(1).replace(',', '.')
                return float(rating)
        except:
            return None
        
        return None
    
    def get_movers_and_shakers(self) -> List[Dict[str, Any]]:
        """
        Get Movers & Shakers (products with biggest rank improvements)
        
        Returns:
            List of product dictionaries
        """
        products = []
        url = f"{self.base_url}/gp/movers-and-shakers/"
        
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            product_items = soup.select('.zg-grid-general-faceout')
            
            for item in product_items[:20]:
                try:
                    title_elem = item.select_one('.p13n-sc-truncate')
                    title = title_elem.get_text(strip=True) if title_elem else 'Unknown'
                    
                    products.append({
                        'title': title[:200],
                        'type': 'mover_shaker'
                    })
                
                except Exception as e:
                    logger.debug(f"Error parsing mover/shaker item: {e}")
                    continue
            
            logger.info(f"Collected {len(products)} Movers & Shakers")
        
        except Exception as e:
            logger.error(f"Error fetching Movers & Shakers: {e}")
        
        return products


# Global collector instance
amazon_collector = AmazonCollector()

