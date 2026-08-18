import os
import tempfile
import subprocess
from datetime import datetime
from typing import Optional, Dict, Any
from github import Github
from github.Repository import Repository
from app.config import settings
from app.models import AppGenerationResponse


class GitHubService:
    def __init__(self):
        self.github = Github(settings.github_token)
        self.username = settings.github_username
    
    async def create_repo_and_deploy(self, 
                                   task_id: str, 
                                   brief: str, 
                                   attachments: list,
                                   checks: list) -> AppGenerationResponse:
        """Create a new repository and deploy it to GitHub Pages"""
        try:
            # Generate repo name
            repo_name = f"llm-app-{task_id}"
            
            # Create repository
            repo = self.github.get_user().create_repo(
                name=repo_name,
                description=f"LLM Generated App: {brief[:100]}",
                private=False,
                auto_init=False
            )
            
            # Create temporary directory for the app
            with tempfile.TemporaryDirectory() as temp_dir:
                # Generate the app using LLM
                app_files = await self._generate_app(brief, attachments, checks, task_id)
                
                # Write files to temp directory
                for file_path, content in app_files.items():
                    full_path = os.path.join(temp_dir, file_path)
                    os.makedirs(os.path.dirname(full_path), exist_ok=True)
                    with open(full_path, 'w', encoding='utf-8') as f:
                        f.write(content)
                
                # Initialize git and push to GitHub
                commit_sha = await self._push_to_github(temp_dir, repo)
            
            # Enable GitHub Pages
            await self._enable_github_pages(repo)
            
            pages_url = f"https://{self.username}.github.io/{repo_name}/"
            
            return AppGenerationResponse(
                success=True,
                repo_url=repo.html_url,
                pages_url=pages_url,
                commit_sha=commit_sha
            )
            
        except Exception as e:
            return AppGenerationResponse(
                success=False,
                error=str(e)
            )
    
    async def update_repo(self, 
                         repo_url: str, 
                         brief: str, 
                         attachments: list,
                         checks: list) -> AppGenerationResponse:
        """Update an existing repository"""
        try:
            # Extract repo name from URL
            repo_name = repo_url.split('/')[-1]
            repo = self.github.get_repo(f"{self.username}/{repo_name}")
            
            # Create temporary directory for the updated app
            with tempfile.TemporaryDirectory() as temp_dir:
                # Generate the updated app using LLM
                app_files = await self._generate_app(brief, attachments, checks, repo_name)
                
                # Write files to temp directory
                for file_path, content in app_files.items():
                    full_path = os.path.join(temp_dir, file_path)
                    os.makedirs(os.path.dirname(full_path), exist_ok=True)
                    with open(full_path, 'w', encoding='utf-8') as f:
                        f.write(content)
                
                # Push updates to GitHub
                commit_sha = await self._push_to_github(temp_dir, repo)
            
            pages_url = f"https://{self.username}.github.io/{repo_name}/"
            
            return AppGenerationResponse(
                success=True,
                repo_url=repo.html_url,
                pages_url=pages_url,
                commit_sha=commit_sha
            )
            
        except Exception as e:
            return AppGenerationResponse(
                success=False,
                error=str(e)
            )
    
    async def _generate_app(self, brief: str, attachments: list, checks: list, task_id: str) -> Dict[str, str]:
        """Generate app files using LLM"""
        from app.llm_service import LLMService
        
        llm_service = LLMService()
        return await llm_service.generate_app(brief, attachments, checks, task_id)
    
    async def _push_to_github(self, temp_dir: str, repo: Repository) -> str:
        """Push files from temp directory to GitHub repository"""
        # Initialize git repository
        subprocess.run(["git", "init"], cwd=temp_dir, check=True)
        
        # Add remote
        subprocess.run([
            "git", "remote", "add", "origin", repo.clone_url.replace("https://", f"https://{settings.github_token}@")
        ], cwd=temp_dir, check=True)
        
        # Add all files
        subprocess.run(["git", "add", "."], cwd=temp_dir, check=True)
        
        # Commit
        subprocess.run([
            "git", "commit", "-m", f"Initial commit: {datetime.now().isoformat()}"
        ], cwd=temp_dir, check=True)
        
        # Push to main branch
        subprocess.run(["git", "push", "-u", "origin", "main"], cwd=temp_dir, check=True)
        
        # Get commit SHA
        result = subprocess.run(["git", "rev-parse", "HEAD"], cwd=temp_dir, capture_output=True, text=True, check=True)
        return result.stdout.strip()
    
    async def _enable_github_pages(self, repo: Repository):
        """Enable GitHub Pages for the repository"""
        # Enable GitHub Pages with GitHub Actions
        pages_content = f"""name: Deploy to GitHub Pages

on:
  push:
    branches: [ main ]

permissions:
  contents: read
  pages: write
  id-token: write

concurrency:
  group: "pages"
  cancel-in-progress: false

jobs:
  deploy:
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    runs-on: ubuntu-latest
    steps:
      - name: Checkout
        uses: actions/checkout@v4
      - name: Setup Pages
        uses: actions/configure-pages@v4
      - name: Upload artifact
        uses: actions/upload-pages-artifact@v3
        with:
          path: '.'
      - name: Deploy to GitHub Pages
        id: deployment
        uses: actions/deploy-pages@v4
"""
        
        try:
            # Create the workflow file
            repo.create_file(
                path=".github/workflows/deploy.yml",
                message="Add GitHub Pages deployment workflow",
                content=pages_content,
                branch="main"
            )
            
            # Enable GitHub Pages in repository settings
            try:
                # Enable GitHub Pages with GitHub Actions as source
                repo.edit(
                    has_pages=True,
                    pages_build_type="workflow"
                )
                print(f"GitHub Pages enabled for {repo.html_url}")
            except Exception as pages_error:
                print(f"Warning: Could not enable GitHub Pages automatically: {pages_error}")
                print("Please enable GitHub Pages manually in repository settings")
                
        except Exception as e:
            # File might already exist, that's okay
            print(f"Warning: Could not create workflow file: {e}")
