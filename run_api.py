#!/usr/bin/env python3
"""
Standalone script to run the FastAPI server
Usage:
    python run_api.py
"""
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.dirname(__file__))

if __name__ == "__main__":
    import uvicorn
    from backend.config import settings
    
    print(f"Starting {settings.PROJECT_NAME} API Server")
    print(f"API will be available at: http://{settings.API_HOST}:{settings.API_PORT}")
    print(f"API documentation: http://{settings.API_HOST}:{settings.API_PORT}/docs")
    
    uvicorn.run(
        "backend.api.main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=True,
        log_level=settings.LOG_LEVEL.lower()
    )

