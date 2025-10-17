#!/usr/bin/env python3
"""
Setup script for managing student secrets.
"""

import sys
import os
import csv
from typing import Dict, List

# Add the app directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from app.database import SessionLocal, StudentSecret
from app.config import settings


def load_secrets_from_csv(csv_file: str) -> Dict[str, str]:
    """Load student secrets from CSV file"""
    secrets = {}
    try:
        with open(csv_file, 'r', newline='', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                email = row.get('email', '').strip()
                secret = row.get('secret', '').strip()
                endpoint = row.get('endpoint', '').strip()
                
                if email and secret:
                    secrets[email] = secret
                    # Store endpoint if provided
                    if endpoint:
                        secrets[f"{email}_endpoint"] = endpoint
    except FileNotFoundError:
        print(f"CSV file not found: {csv_file}")
    except Exception as e:
        print(f"Error reading CSV file: {e}")
    
    return secrets


def save_secrets_to_database(secrets: Dict[str, str]):
    """Save secrets to database"""
    db = SessionLocal()
    try:
        for email, secret in secrets.items():
            if email.endswith('_endpoint'):
                continue
            
            # Check if secret already exists
            existing = db.query(StudentSecret).filter(StudentSecret.email == email).first()
            
            if existing:
                # Update existing secret
                existing.secret = secret
                endpoint = secrets.get(f"{email}_endpoint", "")
                if endpoint:
                    existing.endpoint = endpoint
            else:
                # Create new secret
                endpoint = secrets.get(f"{email}_endpoint", "")
                student_secret = StudentSecret(
                    email=email,
                    secret=secret,
                    endpoint=endpoint
                )
                db.add(student_secret)
        
        db.commit()
        print(f"Successfully saved {len([k for k in secrets.keys() if not k.endswith('_endpoint')])} secrets to database")
        
    except Exception as e:
        db.rollback()
        print(f"Error saving secrets to database: {e}")
    finally:
        db.close()


def verify_secret(email: str, secret: str) -> bool:
    """Verify a student secret"""
    db = SessionLocal()
    try:
        student_secret = db.query(StudentSecret).filter(StudentSecret.email == email).first()
        if student_secret:
            return student_secret.secret == secret
        return False
    finally:
        db.close()


def list_all_secrets():
    """List all secrets in the database"""
    db = SessionLocal()
    try:
        secrets = db.query(StudentSecret).all()
        print(f"Found {len(secrets)} student secrets:")
        for secret in secrets:
            print(f"  {secret.email}: {secret.secret[:10]}... (endpoint: {secret.endpoint})")
    finally:
        db.close()


def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Manage student secrets")
    parser.add_argument("--load-csv", help="Load secrets from CSV file")
    parser.add_argument("--verify", nargs=2, metavar=("EMAIL", "SECRET"), help="Verify a secret")
    parser.add_argument("--list", action="store_true", help="List all secrets")
    
    args = parser.parse_args()
    
    if args.load_csv:
        secrets = load_secrets_from_csv(args.load_csv)
        save_secrets_to_database(secrets)
    elif args.verify:
        email, secret = args.verify
        if verify_secret(email, secret):
            print(f"Secret for {email} is valid")
        else:
            print(f"Secret for {email} is invalid")
    elif args.list:
        list_all_secrets()
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
