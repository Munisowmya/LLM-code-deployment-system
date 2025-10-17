#!/usr/bin/env python3
"""
Round 1 script for LLM Code Deployment evaluation system.
Sends initial task requests to student endpoints.
"""

import csv
import json
import uuid
import hashlib
import httpx
import asyncio
from datetime import datetime
from typing import Dict, Any, List
import logging

from app.task_templates import generate_task_template, get_available_templates
from app.models import TaskRequest

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Round1Processor:
    def __init__(self, submissions_csv: str, tasks_db: str, evaluation_api_url: str):
        self.submissions_csv = submissions_csv
        self.tasks_db = tasks_db
        self.evaluation_api_url = evaluation_api_url
        self.available_templates = get_available_templates()
    
    async def process_submissions(self):
        """Process all submissions and send round 1 tasks"""
        submissions = self._load_submissions()
        tasks_sent = self._load_existing_tasks()
        
        for submission in submissions:
            email = submission['email']
            endpoint = submission['endpoint']
            secret = submission['secret']
            
            # Skip if we already sent a round 1 task to this email/secret
            if self._has_successful_round1(email, secret, tasks_sent):
                logger.info(f"Skipping {email} - already has successful round 1")
                continue
            
            # Generate task
            task_data = await self._generate_task(email, secret, round_num=1)
            
            # Send task to endpoint
            success = await self._send_task_to_endpoint(endpoint, task_data)
            
            # Log task
            self._log_task(task_data, endpoint, success)
    
    def _load_submissions(self) -> List[Dict[str, str]]:
        """Load submissions from CSV file"""
        submissions = []
        try:
            with open(self.submissions_csv, 'r', newline='', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile)
                for row in reader:
                    submissions.append(row)
        except FileNotFoundError:
            logger.error(f"Submissions CSV file not found: {self.submissions_csv}")
            return []
        
        logger.info(f"Loaded {len(submissions)} submissions")
        return submissions
    
    def _load_existing_tasks(self) -> List[Dict[str, Any]]:
        """Load existing tasks from database/file"""
        # In a real implementation, this would query a database
        # For now, return empty list
        return []
    
    def _has_successful_round1(self, email: str, secret: str, tasks: List[Dict[str, Any]]) -> bool:
        """Check if there's already a successful round 1 task for this email/secret"""
        for task in tasks:
            if (task.get('email') == email and 
                task.get('secret') == secret and 
                task.get('round') == '1' and 
                task.get('statuscode') == 200):
                return True
        return False
    
    async def _generate_task(self, email: str, secret: str, round_num: int) -> Dict[str, Any]:
        """Generate a task for the given email and round"""
        # Generate seed based on email and current date
        date_str = datetime.now().strftime("%Y-%m-%d-%H")
        seed = hashlib.md5(f"{email}-{date_str}".encode()).hexdigest()
        
        # Select random template
        import random
        template_id = random.choice(self.available_templates)
        
        # Generate task content
        task_content = generate_task_template(template_id, seed, round_num)
        
        # Generate unique task ID
        brief_hash = hashlib.md5(task_content['brief'].encode()).hexdigest()[:5]
        task_id = f"{template_id}-{brief_hash}"
        
        # Generate nonce
        nonce = str(uuid.uuid4())
        
        # Create task request
        task_data = {
            "email": email,
            "secret": secret,
            "task": task_id,
            "round": str(round_num),
            "nonce": nonce,
            "brief": task_content['brief'],
            "checks": task_content['checks'],
            "evaluation_url": self.evaluation_api_url,
            "attachments": [attachment.dict() for attachment in task_content.get('attachments', [])]
        }
        
        return task_data
    
    async def _send_task_to_endpoint(self, endpoint: str, task_data: Dict[str, Any]) -> bool:
        """Send task to student endpoint"""
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    endpoint,
                    json=task_data,
                    headers={"Content-Type": "application/json"}
                )
                
                if response.status_code == 200:
                    logger.info(f"Successfully sent task to {endpoint}")
                    return True
                else:
                    logger.warning(f"Endpoint {endpoint} returned status {response.status_code}")
                    return False
                    
        except Exception as e:
            logger.error(f"Failed to send task to {endpoint}: {e}")
            return False
    
    def _log_task(self, task_data: Dict[str, Any], endpoint: str, success: bool):
        """Log task to database/file"""
        task_log = {
            "timestamp": datetime.now().isoformat(),
            "email": task_data["email"],
            "task": task_data["task"],
            "round": task_data["round"],
            "nonce": task_data["nonce"],
            "brief": task_data["brief"],
            "attachments": json.dumps(task_data["attachments"]),
            "checks": json.dumps(task_data["checks"]),
            "evaluation_url": task_data["evaluation_url"],
            "endpoint": endpoint,
            "statuscode": 200 if success else 500,
            "secret": task_data["secret"]
        }
        
        # In a real implementation, this would write to a database
        # For now, just log it
        logger.info(f"Logged task: {task_log}")


async def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Round 1 task processor")
    parser.add_argument("--submissions", required=True, help="Path to submissions CSV file")
    parser.add_argument("--tasks-db", required=True, help="Path to tasks database/file")
    parser.add_argument("--evaluation-url", required=True, help="Evaluation API URL")
    
    args = parser.parse_args()
    
    processor = Round1Processor(
        submissions_csv=args.submissions,
        tasks_db=args.tasks_db,
        evaluation_api_url=args.evaluation_url
    )
    
    await processor.process_submissions()


if __name__ == "__main__":
    asyncio.run(main())
