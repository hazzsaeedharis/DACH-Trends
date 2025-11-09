#!/usr/bin/env python3
"""
Standalone script to run trend collection
Usage:
    python run_collection.py          # Run scheduler (daily at configured time)
    python run_collection.py once     # Run collection once immediately
"""
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.dirname(__file__))

from backend.scheduler.daily_job import run_scheduler, run_once

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "once":
        print("Running collection once...")
        run_once()
    else:
        print("Starting scheduler...")
        run_scheduler()

