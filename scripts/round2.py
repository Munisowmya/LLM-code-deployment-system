#!/usr/bin/env python3
"""
Round 2 script for LLM Code Deployment evaluation system.
Sends revision task requests to student endpoints based on round 1 results.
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


class Round2Processor:
    def __init__(self, repos_db: str, results_db: str, tasks_db: str, evaluation_api_url: str):
        self.repos_db = repos_db
        self.results_db = results_db
        self.tasks_db = tasks_db
        self.evaluation_api_url = evaluation_api_url
        self.available_templates = get_available_templates()
    
    async def process_revisions(self):
        """Process all repositories and send round 2 tasks"""
        repos = self._load_repositories()
        results = self._load_results()
        tasks_sent = self._load_existing_tasks()
        
        for repo_data in repos:
            email = repo_data['email']
            task = repo_data['task']
            secret = repo_data.get('secret', '')  # We'll need to store this
            
            # Skip if we already sent a round 2 task for this email/task
            if self._has_successful_round2(email, task, tasks_sent):
                logger.info(f"Skipping {email}/{task} - already has successful round 2")
                continue
            
            # Get the original task data to determine template
            template_id = self._extract_template_id(task)
            
            # Generate round 2 task
            task_data = await self._generate_round2_task(email, secret, template_id, task)
            
            # Find the original endpoint (this would need to be stored)
            endpoint = self._get_endpoint_for_email(email)
            if not endpoint:
                logger.warning(f"No endpoint found for {email}")
                continue
            
            # Send task to endpoint
            success = await self._send_task_to_endpoint(endpoint, task_data)
            
            # Log task
            self._log_task(task_data, endpoint, success)
    
    def _load_repositories(self) -> List[Dict[str, Any]]:
        """Load repositories from database/file"""
        # In a real implementation, this would query a database
        # For now, return empty list
        return []
    
    def _load_results(self) -> List[Dict[str, Any]]:
        """Load evaluation results from database/file"""
        # In a real implementation, this would query a database
        # For now, return empty list
        return []
    
    def _load_existing_tasks(self) -> List[Dict[str, Any]]:
        """Load existing tasks from database/file"""
        # In a real implementation, this would query a database
        # For now, return empty list
        return []
    
    def _has_successful_round2(self, email: str, task: str, tasks: List[Dict[str, Any]]) -> bool:
        """Check if there's already a successful round 2 task for this email/task"""
        for task_data in tasks:
            if (task_data.get('email') == email and 
                task_data.get('task') == task and 
                task_data.get('round') == '2' and 
                task_data.get('statuscode') == 200):
                return True
        return False
    
    def _extract_template_id(self, task_id: str) -> str:
        """Extract template ID from task ID"""
        # Task ID format: template-id-hash
        parts = task_id.split('-')
        if len(parts) >= 2:
            return f"{parts[0]}-{parts[1]}"
        return parts[0] if parts else "default"
    
    def _get_endpoint_for_email(self, email: str) -> str:
        """Get the endpoint URL for a given email"""
        # In a real implementation, this would query the submissions database
        # For now, return a placeholder
        return f"https://{email.replace('@', '-')}.example.com/api/build"
    
    async def _generate_round2_task(self, email: str, secret: str, template_id: str, original_task: str) -> Dict[str, Any]:
        """Generate a round 2 task for the given email and template"""
        # Generate seed based on email and current date
        date_str = datetime.now().strftime("%Y-%m-%d-%H")
        seed = hashlib.md5(f"{email}-{date_str}".encode()).hexdigest()
        
        # Generate round 2 task content
        task_content = generate_task_template(template_id, seed, round_num=2)
        
        # Use the same task ID as round 1
        task_id = original_task
        
        # Generate new nonce
        nonce = str(uuid.uuid4())
        
        # Create task request
        task_data = {
            "email": email,
            "secret": secret,
            "task": task_id,
            "round": "2",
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
                    logger.info(f"Successfully sent round 2 task to {endpoint}")
                    return True
                else:
                    logger.warning(f"Endpoint {endpoint} returned status {response.status_code}")
                    return False
                    
        except Exception as e:
            logger.error(f"Failed to send round 2 task to {endpoint}: {e}")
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
        logger.info(f"Logged round 2 task: {task_log}")


async def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Round 2 task processor")
    parser.add_argument("--repos-db", required=True, help="Path to repositories database/file")
    parser.add_argument("--results-db", required=True, help="Path to results database/file")
    parser.add_argument("--tasks-db", required=True, help="Path to tasks database/file")
    parser.add_argument("--evaluation-url", required=True, help="Evaluation API URL")
    
    args = parser.parse_args()
    
    processor = Round2Processor(
        repos_db=args.repos_db,
        results_db=args.results_db,
        tasks_db=args.tasks_db,
        evaluation_api_url=args.evaluation_url
    )
    
    await processor.process_revisions()


if __name__ == "__main__":
    asyncio.run(main())
