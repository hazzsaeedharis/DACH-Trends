"""
FastAPI main application
Provides REST API endpoints for trend data
"""
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import List, Optional
from datetime import datetime, timedelta
from loguru import logger

from backend.config import settings
from backend.storage.database import db
from backend.storage.local_storage import local_storage
from backend.storage.s3_manager import s3_manager
from backend.analyzer.trend_analyzer import trend_analyzer

# Create FastAPI app
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="API for tracking trends in the DACH region"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Root endpoint - API status"""
    return {
        "name": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "status": "operational",
        "endpoints": {
            "trends_latest": "/api/trends/latest",
            "trends_history": "/api/trends/history",
            "trends_by_date": "/api/trends/{date}",
            "trends_by_industry": "/api/trends/industry/{industry}",
            "spikes": "/api/spikes",
            "analytics": "/api/analytics",
            "health": "/health"
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "services": {
            "database": True,
            "local_storage": True,
            "s3_storage": s3_manager.enabled,
            "groq_analyzer": trend_analyzer.enabled
        }
    }


@app.get("/api/trends/latest")
async def get_latest_trends(
    limit: int = Query(50, ge=1, le=200, description="Number of trends to return"),
    source: Optional[str] = Query(None, description="Filter by source (google_trends, twitter, reddit, etc.)"),
    industry: Optional[str] = Query(None, description="Filter by industry")
):
    """
    Get the latest trends from the most recent collection
    
    - **limit**: Number of trends to return (1-200)
    - **source**: Optional filter by data source
    - **industry**: Optional filter by industry category
    """
    try:
        trends = db.get_latest_trends(limit=limit)
        
        # Apply filters
        if source:
            trends = [t for t in trends if t.get('source') == source]
        
        if industry:
            trends = [t for t in trends if t.get('industry') == industry]
        
        # Sort by volume (descending) - nulls last
        trends = sorted(
            trends, 
            key=lambda x: (x.get('volume') is None, -(x.get('volume') or 0))
        )
        
        return {
            "count": len(trends),
            "trends": trends,
            "date": trends[0]['date'] if trends else None
        }
    
    except Exception as e:
        logger.error(f"Error getting latest trends: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/trends/history")
async def get_trends_history(
    days: int = Query(7, ge=1, le=30, description="Number of days of history"),
    source: Optional[str] = Query(None, description="Filter by source")
):
    """
    Get trend history for the past N days
    
    - **days**: Number of days to retrieve (1-30)
    - **source**: Optional filter by data source
    """
    try:
        trends = db.get_trends_history(days=days)
        
        if source:
            trends = [t for t in trends if t.get('source') == source]
        
        # Group by date
        trends_by_date = {}
        for trend in trends:
            date = trend['date']
            if date not in trends_by_date:
                trends_by_date[date] = []
            trends_by_date[date].append(trend)
        
        # Sort each date's trends by volume (descending)
        for date in trends_by_date:
            trends_by_date[date] = sorted(
                trends_by_date[date],
                key=lambda x: (x.get('volume') is None, -(x.get('volume') or 0))
            )
        
        return {
            "days": days,
            "count": len(trends),
            "dates": sorted(trends_by_date.keys(), reverse=True),
            "trends_by_date": trends_by_date
        }
    
    except Exception as e:
        logger.error(f"Error getting trend history: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/trends/{date}")
async def get_trends_by_date(
    date: str,
    source: Optional[str] = Query(None, description="Filter by source")
):
    """
    Get trends for a specific date
    
    - **date**: Date in YYYY-MM-DD format
    - **source**: Optional filter by data source
    """
    try:
        # Validate date format
        datetime.strptime(date, "%Y-%m-%d")
        
        trends = db.get_trends_by_date(date=date, source=source)
        
        return {
            "date": date,
            "count": len(trends),
            "trends": trends
        }
    
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD")
    except Exception as e:
        logger.error(f"Error getting trends for date {date}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/trends/industry/{industry}")
async def get_trends_by_industry(
    industry: str,
    days: int = Query(7, ge=1, le=30, description="Number of days of history")
):
    """
    Get trends filtered by industry category
    
    - **industry**: Industry name (e.g., Technology, Food & Beverage)
    - **days**: Number of days of history (1-30)
    """
    try:
        trends = db.get_trends_by_industry(industry=industry, days=days)
        
        return {
            "industry": industry,
            "days": days,
            "count": len(trends),
            "trends": trends
        }
    
    except Exception as e:
        logger.error(f"Error getting trends for industry {industry}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/spikes")
async def get_spike_events(
    days: int = Query(7, ge=1, le=30, description="Number of days of history")
):
    """
    Get recent spike events (viral trends across multiple platforms)
    
    - **days**: Number of days of history (1-30)
    """
    try:
        spikes = db.get_spike_events(days=days)
        
        # Parse JSON fields
        for spike in spikes:
            if 'platforms' in spike and isinstance(spike['platforms'], str):
                import json
                spike['platforms'] = json.loads(spike['platforms'])
            if 'metadata' in spike and isinstance(spike['metadata'], str):
                import json
                spike['metadata'] = json.loads(spike['metadata'])
        
        return {
            "days": days,
            "count": len(spikes),
            "spikes": spikes
        }
    
    except Exception as e:
        logger.error(f"Error getting spike events: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/analytics")
async def get_analytics(
    days: int = Query(7, ge=1, le=30, description="Number of days for analytics")
):
    """
    Get aggregated analytics and insights
    
    - **days**: Number of days for analytics (1-30)
    """
    try:
        trends = db.get_trends_history(days=days)
        
        # Analyze trends
        correlation = trend_analyzer.correlate_trends(trends)
        
        # Get spike events
        spikes = db.get_spike_events(days=days)
        
        # Calculate statistics
        total_trends = len(trends)
        unique_keywords = len(set(t['keyword'] for t in trends))
        
        # Top industries
        industry_counts = correlation.get('industries', {})
        top_industries = sorted(industry_counts.items(), key=lambda x: x[1], reverse=True)[:5]
        
        # Top sources
        source_counts = correlation.get('platforms', {})
        
        return {
            "period": {
                "days": days,
                "start_date": (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d"),
                "end_date": datetime.now().strftime("%Y-%m-%d")
            },
            "summary": {
                "total_trends": total_trends,
                "unique_keywords": unique_keywords,
                "spike_events": len(spikes),
                "top_industry": correlation.get('top_industry')
            },
            "by_industry": dict(top_industries),
            "by_source": source_counts,
            "recent_spikes": spikes[:5]  # Top 5 spikes
        }
    
    except Exception as e:
        logger.error(f"Error getting analytics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/sources")
async def get_available_sources():
    """Get list of available data sources"""
    return {
        "sources": [
            {"id": "google_trends", "name": "Google Trends", "enabled": True},
            {"id": "twitter", "name": "Twitter/X", "enabled": True},
            {"id": "reddit", "name": "Reddit", "enabled": True},
            {"id": "instagram", "name": "Instagram", "enabled": True},
            {"id": "tiktok", "name": "TikTok", "enabled": True},
            {"id": "amazon", "name": "Amazon Best Sellers", "enabled": True}
        ]
    }


@app.get("/api/industries")
async def get_industries():
    """Get list of available industry categories"""
    return {
        "industries": trend_analyzer.INDUSTRIES
    }


@app.post("/api/collect")
async def trigger_collection():
    """
    Manually trigger data collection (for testing)
    
    Note: This endpoint is for development/testing. In production, use the scheduler.
    """
    try:
        from backend.scheduler.daily_job import collect_and_store_trends
        
        result = await collect_and_store_trends()
        
        return {
            "status": "success",
            "message": "Collection triggered",
            "result": result
        }
    
    except Exception as e:
        logger.error(f"Error triggering collection: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    
    logger.info(f"Starting {settings.PROJECT_NAME} API server")
    uvicorn.run(
        "backend.api.main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=True,
        log_level=settings.LOG_LEVEL.lower()
    )

