#!/usr/bin/env python3
"""
Setup script for LLM Code Deployment System
"""

import os
import sys
import subprocess
from pathlib import Path


def run_command(command, description):
    """Run a command and handle errors"""
    print(f"[INFO] {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"[SUCCESS] {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"[ERROR] {description} failed: {e.stderr}")
        return False


def check_requirements():
    """Check if required tools are installed"""
    print("[INFO] Checking requirements...")
    
    requirements = {
        "python": "python --version",
        "git": "git --version",
        "pip": "pip --version"
    }
    
    missing = []
    for tool, command in requirements.items():
        if not run_command(command, f"Checking {tool}"):
            missing.append(tool)
    
    if missing:
        print(f"[ERROR] Missing required tools: {', '.join(missing)}")
        print("Please install the missing tools and try again.")
        return False
    
    print("[SUCCESS] All requirements satisfied")
    return True


def setup_environment():
    """Setup the environment"""
    print("[INFO] Setting up environment...")
    
    # Create .env file if it doesn't exist
    env_file = Path(".env")
    if not env_file.exists():
        print("[INFO] Creating .env file from template...")
        env_example = Path("env.example")
        if env_example.exists():
            env_file.write_text(env_example.read_text())
            print("[SUCCESS] .env file created. Please edit it with your configuration.")
        else:
            print("[ERROR] env.example file not found")
            return False
    else:
        print("[SUCCESS] .env file already exists")
    
    return True


def install_dependencies():
    """Install Python dependencies"""
    print("[INFO] Installing dependencies...")
    
    if not run_command("pip install -r requirements.txt", "Installing Python packages"):
        return False
    
    if not run_command("playwright install", "Installing Playwright browsers"):
        return False
    
    return True


def initialize_database():
    """Initialize the database"""
    print("[INFO] Initializing database...")
    
    if not run_command("python scripts/init_db.py", "Creating database tables"):
        return False
    
    return True


def setup_sample_data():
    """Setup sample data"""
    print("[INFO] Setting up sample data...")
    
    # Create sample secrets
    if not run_command("python scripts/setup_secrets.py --load-csv scripts/sample_submissions.csv", "Loading sample secrets"):
        print("[WARNING] Could not load sample secrets. You may need to configure them manually.")
    
    return True


def main():
    """Main setup function"""
    print("LLM Code Deployment System Setup")
    print("=" * 50)
    
    steps = [
        ("Checking requirements", check_requirements),
        ("Setting up environment", setup_environment),
        ("Installing dependencies", install_dependencies),
        ("Initializing database", initialize_database),
        ("Setting up sample data", setup_sample_data)
    ]
    
    for description, func in steps:
        print(f"\n[STEP] {description}")
        if not func():
            print(f"\n[ERROR] Setup failed at: {description}")
            print("Please fix the issues and run setup again.")
            sys.exit(1)
    
    print("\n" + "=" * 50)
    print("[SUCCESS] Setup completed successfully!")
    print("\n[NEXT STEPS]")
    print("1. Edit .env file with your configuration:")
    print("   - GitHub token and username")
    print("   - OpenAI API key")
    print("   - Other settings as needed")
    print("\n2. Start the API server:")
    print("   python -m app.main")
    print("\n3. Visit http://localhost:8000/docs for API documentation")
    print("\n4. Run tests to verify everything works:")
    print("   pytest tests/")
    print("\nSee README.md for detailed usage instructions")


if __name__ == "__main__":
    main()
