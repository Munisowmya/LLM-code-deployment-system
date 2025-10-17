#!/usr/bin/env python3
"""
Initialize the database for the LLM Code Deployment system.
"""

import sys
import os

# Add the app directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from app.database import init_database
from app.config import settings


def main():
    """Initialize the database"""
    print("Initializing LLM Code Deployment database...")
    print(f"Database URL: {settings.database_url}")
    
    try:
        init_database()
        print("Database initialization completed successfully!")
    except Exception as e:
        print(f"Error initializing database: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
