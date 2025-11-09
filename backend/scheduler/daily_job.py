"""
Daily job scheduler for automated trend collection
Runs data collection from all sources and stores results
"""
import asyncio
from datetime import datetime
from typing import Dict, List, Any
from loguru import logger

from backend.config import settings
from backend.collectors.google_trends import google_trends_collector
from backend.collectors.twitter_collector import twitter_collector
# Reddit disabled - API permission issues (can enable later)
# from backend.collectors.reddit_collector import reddit_collector

# Instagram & TikTok - basic scraping enabled
from backend.collectors.instagram_collector import instagram_collector
from backend.collectors.tiktok_collector import tiktok_collector

from backend.collectors.amazon_collector import amazon_collector
from backend.analyzer.trend_analyzer import trend_analyzer
from backend.storage.database import db
from backend.storage.local_storage import local_storage
from backend.storage.s3_manager import s3_manager


# List of all collectors
COLLECTORS = [
    google_trends_collector,
    twitter_collector,
    # reddit_collector,  # Disabled - API permission issues
    instagram_collector,
    tiktok_collector,
    amazon_collector
]


async def collect_and_store_trends() -> Dict[str, Any]:
    """
    Main collection function - collect from all sources and store
    
    Returns:
        Dictionary with collection results
    """
    logger.info("=" * 80)
    logger.info("Starting daily trend collection")
    logger.info("=" * 80)
    
    collection_date = datetime.now().strftime("%Y-%m-%d")
    results = {
        "date": collection_date,
        "timestamp": datetime.now().isoformat(),
        "sources": {},
        "total_trends": 0,
        "spikes_detected": 0,
        "errors": []
    }
    
    all_trends = []
    
    # Collect from all sources
    for collector in COLLECTORS:
        try:
            logger.info(f"Collecting from {collector.name}...")
            trends = collector.safe_collect()
            
            if trends:
                # Analyze and categorize trends
                enhanced_trends = trend_analyzer.analyze_trend_batch(trends)
                
                # Store in database
                for trend in enhanced_trends:
                    try:
                        trend['date'] = collection_date
                        db.insert_trend(trend)
                    except Exception as e:
                        logger.error(f"Error storing trend in database: {e}")
                
                # Store locally
                try:
                    local_storage.save_trends(collector.name, enhanced_trends, collection_date)
                except Exception as e:
                    logger.error(f"Error saving trends locally: {e}")
                    results["errors"].append(f"{collector.name}: local storage failed")
                
                # Store in S3 if enabled
                if s3_manager.enabled:
                    try:
                        s3_manager.upload_trends(collector.name, enhanced_trends, collection_date)
                    except Exception as e:
                        logger.error(f"Error uploading to S3: {e}")
                        results["errors"].append(f"{collector.name}: S3 upload failed")
                
                all_trends.extend(enhanced_trends)
                
                results["sources"][collector.name] = {
                    "count": len(trends),
                    "status": "success"
                }
                
                logger.success(f"✓ {collector.name}: {len(trends)} trends collected")
            else:
                results["sources"][collector.name] = {
                    "count": 0,
                    "status": "no_data"
                }
                logger.warning(f"✗ {collector.name}: No trends collected")
        
        except Exception as e:
            logger.error(f"✗ {collector.name}: Collection failed - {e}")
            results["sources"][collector.name] = {
                "count": 0,
                "status": "error",
                "error": str(e)
            }
            results["errors"].append(f"{collector.name}: {str(e)}")
    
    # Detect spike events
    try:
        logger.info("Detecting spike events...")
        spikes = trend_analyzer.detect_spikes(all_trends)
        
        for spike in spikes:
            # Generate description
            description = trend_analyzer.generate_spike_description(spike)
            spike['description'] = description
            
            # Store spike event
            db.insert_spike_event({
                'keyword': spike['keyword'],
                'detected_at': collection_date,
                'platforms': spike['platforms'],
                'spike_score': spike['spike_score'],
                'description': description,
                'metadata': {
                    'occurrence_count': spike['occurrence_count'],
                    'total_volume': spike['total_volume']
                }
            })
        
        results["spikes_detected"] = len(spikes)
        logger.success(f"✓ Detected {len(spikes)} spike events")
    
    except Exception as e:
        logger.error(f"Error detecting spikes: {e}")
        results["errors"].append(f"spike_detection: {str(e)}")
    
    # Final statistics
    results["total_trends"] = len(all_trends)
    
    logger.info("=" * 80)
    logger.info(f"Collection complete!")
    logger.info(f"Total trends: {results['total_trends']}")
    logger.info(f"Spike events: {results['spikes_detected']}")
    logger.info(f"Errors: {len(results['errors'])}")
    logger.info("=" * 80)
    
    return results


def run_scheduler():
    """
    Run the scheduler with APScheduler
    Executes daily collection at configured time
    """
    from apscheduler.schedulers.blocking import BlockingScheduler
    from apscheduler.triggers.cron import CronTrigger
    import pytz
    
    scheduler = BlockingScheduler()
    
    # Parse collection time (HH:MM format)
    try:
        hour, minute = map(int, settings.COLLECTION_TIME.split(':'))
    except:
        logger.warning(f"Invalid COLLECTION_TIME format: {settings.COLLECTION_TIME}, using default 03:00")
        hour, minute = 3, 0
    
    # Create timezone
    try:
        tz = pytz.timezone(settings.TIMEZONE)
    except:
        logger.warning(f"Invalid TIMEZONE: {settings.TIMEZONE}, using UTC")
        tz = pytz.UTC
    
    # Schedule daily collection
    scheduler.add_job(
        lambda: asyncio.run(collect_and_store_trends()),
        trigger=CronTrigger(hour=hour, minute=minute, timezone=tz),
        id='daily_collection',
        name='Daily trend collection',
        replace_existing=True
    )
    
    logger.info(f"Scheduler started - Daily collection at {hour:02d}:{minute:02d} {settings.TIMEZONE}")
    logger.info("Press Ctrl+C to exit")
    
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        logger.info("Scheduler stopped")


def run_once():
    """Run collection once (for testing/manual execution)"""
    logger.info("Running collection once...")
    result = asyncio.run(collect_and_store_trends())
    return result


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "once":
        # Run once
        run_once()
    else:
        # Run scheduler
        run_scheduler()

