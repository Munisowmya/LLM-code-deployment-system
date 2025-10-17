#!/usr/bin/env python3
"""
Evaluation script for LLM Code Deployment system.
Performs static, dynamic, and LLM-based checks on submitted repositories.
"""

import asyncio
import json
import logging
import os
import tempfile
from datetime import datetime
from typing import Dict, Any, List, Optional
import httpx
from playwright.async_api import async_playwright
import openai

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RepositoryEvaluator:
    def __init__(self, openai_api_key: str, github_token: str):
        self.openai_api_key = openai_api_key
        self.github_token = github_token
        self.client = openai.OpenAI(api_key=openai_api_key)
    
    async def evaluate_repository(self, repo_data: Dict[str, Any]) -> Dict[str, Any]:
        """Evaluate a single repository"""
        repo_url = repo_data['repo_url']
        commit_sha = repo_data['commit_sha']
        pages_url = repo_data['pages_url']
        task_id = repo_data['task']
        
        logger.info(f"Evaluating repository: {repo_url}")
        
        results = {
            'timestamp': datetime.now().isoformat(),
            'email': repo_data['email'],
            'task': task_id,
            'round': repo_data['round'],
            'repo_url': repo_url,
            'commit_sha': commit_sha,
            'pages_url': pages_url,
            'checks': []
        }
        
        try:
            # Clone repository to temporary directory
            with tempfile.TemporaryDirectory() as temp_dir:
                await self._clone_repository(repo_url, temp_dir, commit_sha)
                
                # Perform static checks
                static_results = await self._perform_static_checks(temp_dir, task_id)
                results['checks'].extend(static_results)
                
                # Perform LLM-based checks
                llm_results = await self._perform_llm_checks(temp_dir, task_id)
                results['checks'].extend(llm_results)
                
                # Perform dynamic checks with Playwright
                dynamic_results = await self._perform_dynamic_checks(pages_url, task_id)
                results['checks'].extend(dynamic_results)
                
        except Exception as e:
            logger.error(f"Error evaluating repository {repo_url}: {e}")
            results['checks'].append({
                'check': 'general_error',
                'score': 0,
                'reason': f'Evaluation failed: {str(e)}',
                'logs': str(e)
            })
        
        return results
    
    async def _clone_repository(self, repo_url: str, temp_dir: str, commit_sha: str):
        """Clone repository to temporary directory"""
        import subprocess
        
        try:
            # Clone repository
            clone_url = repo_url.replace('https://github.com/', f'https://{self.github_token}@github.com/')
            subprocess.run([
                'git', 'clone', clone_url, temp_dir
            ], check=True, capture_output=True)
            
            # Checkout specific commit
            subprocess.run([
                'git', 'checkout', commit_sha
            ], cwd=temp_dir, check=True, capture_output=True)
            
            logger.info(f"Successfully cloned repository to {temp_dir}")
            
        except subprocess.CalledProcessError as e:
            raise Exception(f"Failed to clone repository: {e.stderr.decode()}")
    
    async def _perform_static_checks(self, repo_path: str, task_id: str) -> List[Dict[str, Any]]:
        """Perform static checks on the repository"""
        results = []
        
        # Check for MIT license
        license_path = os.path.join(repo_path, 'LICENSE')
        if os.path.exists(license_path):
            with open(license_path, 'r', encoding='utf-8') as f:
                license_content = f.read()
                if 'MIT License' in license_content:
                    results.append({
                        'check': 'mit_license',
                        'score': 1,
                        'reason': 'MIT license found and valid',
                        'logs': 'License check passed'
                    })
                else:
                    results.append({
                        'check': 'mit_license',
                        'score': 0,
                        'reason': 'License file exists but not MIT',
                        'logs': 'License content does not contain MIT License'
                    })
        else:
            results.append({
                'check': 'mit_license',
                'score': 0,
                'reason': 'No LICENSE file found',
                'logs': 'LICENSE file missing'
            })
        
        # Check for README.md
        readme_path = os.path.join(repo_path, 'README.md')
        if os.path.exists(readme_path):
            with open(readme_path, 'r', encoding='utf-8') as f:
                readme_content = f.read()
                if len(readme_content) > 100:  # Basic length check
                    results.append({
                        'check': 'readme_exists',
                        'score': 1,
                        'reason': 'README.md found and has content',
                        'logs': f'README length: {len(readme_content)} characters'
                    })
                else:
                    results.append({
                        'check': 'readme_exists',
                        'score': 0.5,
                        'reason': 'README.md exists but too short',
                        'logs': f'README length: {len(readme_content)} characters'
                    })
        else:
            results.append({
                'check': 'readme_exists',
                'score': 0,
                'reason': 'No README.md found',
                'logs': 'README.md file missing'
            })
        
        # Check for index.html
        index_path = os.path.join(repo_path, 'index.html')
        if os.path.exists(index_path):
            results.append({
                'check': 'index_html_exists',
                'score': 1,
                'reason': 'index.html found',
                'logs': 'Main HTML file present'
            })
        else:
            results.append({
                'check': 'index_html_exists',
                'score': 0,
                'reason': 'No index.html found',
                'logs': 'index.html file missing'
            })
        
        return results
    
    async def _perform_llm_checks(self, repo_path: str, task_id: str) -> List[Dict[str, Any]]:
        """Perform LLM-based checks on code and documentation"""
        results = []
        
        try:
            # Read README.md for quality assessment
            readme_path = os.path.join(repo_path, 'README.md')
            if os.path.exists(readme_path):
                with open(readme_path, 'r', encoding='utf-8') as f:
                    readme_content = f.read()
                
                readme_score = await self._evaluate_readme_quality(readme_content)
                results.append({
                    'check': 'readme_quality',
                    'score': readme_score,
                    'reason': f'README quality score: {readme_score}',
                    'logs': f'LLM evaluation of README content'
                })
            
            # Read and evaluate code quality
            code_files = self._find_code_files(repo_path)
            if code_files:
                code_content = ""
                for file_path in code_files:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        code_content += f"\n--- {file_path} ---\n{f.read()}"
                
                code_score = await self._evaluate_code_quality(code_content)
                results.append({
                    'check': 'code_quality',
                    'score': code_score,
                    'reason': f'Code quality score: {code_score}',
                    'logs': f'LLM evaluation of code files: {", ".join(code_files)}'
                })
            
        except Exception as e:
            logger.error(f"Error in LLM checks: {e}")
            results.append({
                'check': 'llm_checks',
                'score': 0,
                'reason': f'LLM evaluation failed: {str(e)}',
                'logs': str(e)
            })
        
        return results
    
    async def _perform_dynamic_checks(self, pages_url: str, task_id: str) -> List[Dict[str, Any]]:
        """Perform dynamic checks using Playwright"""
        results = []
        
        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch()
                page = await browser.new_page()
                
                # Navigate to the page
                response = await page.goto(pages_url, timeout=30000)
                
                if response and response.status == 200:
                    results.append({
                        'check': 'pages_accessibility',
                        'score': 1,
                        'reason': 'GitHub Pages accessible and returns 200',
                        'logs': f'Page loaded successfully: {pages_url}'
                    })
                    
                    # Perform task-specific checks based on task ID
                    task_specific_results = await self._perform_task_specific_checks(page, task_id)
                    results.extend(task_specific_results)
                    
                else:
                    results.append({
                        'check': 'pages_accessibility',
                        'score': 0,
                        'reason': f'GitHub Pages not accessible: {response.status if response else "No response"}',
                        'logs': f'Failed to load page: {pages_url}'
                    })
                
                await browser.close()
                
        except Exception as e:
            logger.error(f"Error in dynamic checks: {e}")
            results.append({
                'check': 'dynamic_checks',
                'score': 0,
                'reason': f'Dynamic evaluation failed: {str(e)}',
                'logs': str(e)
            })
        
        return results
    
    async def _perform_task_specific_checks(self, page, task_id: str) -> List[Dict[str, Any]]:
        """Perform checks specific to the task type"""
        results = []
        
        try:
            # Get task template to know what checks to perform
            from app.task_templates import generate_task_template
            import hashlib
            
            # Generate the same seed used for the task
            seed = hashlib.md5(f"test-{datetime.now().strftime('%Y-%m-%d')}".encode()).hexdigest()
            
            # This is a simplified version - in reality, we'd need to store the original task data
            # For now, we'll perform some basic checks
            
            # Check if page has required elements
            title = await page.title()
            if title:
                results.append({
                    'check': 'page_title',
                    'score': 1,
                    'reason': f'Page has title: {title}',
                    'logs': f'Page title found: {title}'
                })
            else:
                results.append({
                    'check': 'page_title',
                    'score': 0,
                    'reason': 'No page title found',
                    'logs': 'Page title missing'
                })
            
            # Check for common elements
            body_content = await page.text_content('body')
            if body_content and len(body_content.strip()) > 0:
                results.append({
                    'check': 'page_content',
                    'score': 1,
                    'reason': 'Page has content',
                    'logs': f'Page content length: {len(body_content)} characters'
                })
            else:
                results.append({
                    'check': 'page_content',
                    'score': 0,
                    'reason': 'Page has no content',
                    'logs': 'Page body is empty'
                })
            
        except Exception as e:
            logger.error(f"Error in task-specific checks: {e}")
            results.append({
                'check': 'task_specific_checks',
                'score': 0,
                'reason': f'Task-specific evaluation failed: {str(e)}',
                'logs': str(e)
            })
        
        return results
    
    def _find_code_files(self, repo_path: str) -> List[str]:
        """Find code files in the repository"""
        code_files = []
        for root, dirs, files in os.walk(repo_path):
            for file in files:
                if file.endswith(('.html', '.css', '.js', '.py', '.ts', '.jsx', '.tsx')):
                    code_files.append(os.path.join(root, file))
        return code_files
    
    async def _evaluate_readme_quality(self, readme_content: str) -> float:
        """Use LLM to evaluate README quality"""
        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are an expert technical writer. Rate the quality of README documentation on a scale of 0 to 1. Consider completeness, clarity, structure, and usefulness."},
                    {"role": "user", "content": f"Rate this README.md content:\n\n{readme_content[:2000]}"}
                ],
                temperature=0.3,
                max_tokens=100
            )
            
            # Parse the response to extract a score
            content = response.choices[0].message.content
            # Simple extraction of numeric score
            import re
            numbers = re.findall(r'0\.\d+', content)
            if numbers:
                return float(numbers[0])
            else:
                return 0.5  # Default score
                
        except Exception as e:
            logger.error(f"Error evaluating README: {e}")
            return 0.0
    
    async def _evaluate_code_quality(self, code_content: str) -> float:
        """Use LLM to evaluate code quality"""
        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are an expert software engineer. Rate the quality of code on a scale of 0 to 1. Consider correctness, readability, structure, best practices, and functionality."},
                    {"role": "user", "content": f"Rate this code quality:\n\n{code_content[:2000]}"}
                ],
                temperature=0.3,
                max_tokens=100
            )
            
            # Parse the response to extract a score
            content = response.choices[0].message.content
            # Simple extraction of numeric score
            import re
            numbers = re.findall(r'0\.\d+', content)
            if numbers:
                return float(numbers[0])
            else:
                return 0.5  # Default score
                
        except Exception as e:
            logger.error(f"Error evaluating code: {e}")
            return 0.0


async def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(description="Repository evaluator")
    parser.add_argument("--repos-db", required=True, help="Path to repositories database/file")
    parser.add_argument("--results-db", required=True, help="Path to results database/file")
    parser.add_argument("--openai-key", required=True, help="OpenAI API key")
    parser.add_argument("--github-token", required=True, help="GitHub token")
    
    args = parser.parse_args()
    
    evaluator = RepositoryEvaluator(args.openai_key, args.github_token)
    
    # Load repositories to evaluate
    repos = load_repositories(args.repos_db)
    
    for repo_data in repos:
        result = await evaluator.evaluate_repository(repo_data)
        save_result(result, args.results_db)


def load_repositories(repos_db: str) -> List[Dict[str, Any]]:
    """Load repositories from database/file"""
    # In a real implementation, this would query a database
    # For now, return empty list
    return []


def save_result(result: Dict[str, Any], results_db: str):
    """Save evaluation result to database/file"""
    # In a real implementation, this would write to a database
    logger.info(f"Saving result: {result}")


if __name__ == "__main__":
    asyncio.run(main())
