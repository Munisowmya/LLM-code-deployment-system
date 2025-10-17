from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from typing import Dict, Any
import asyncio
import httpx
from app.models import TaskRequest, EvaluationResponse
from app.config import settings
from app.github_service import GitHubService
from app.task_templates import generate_task_template, get_available_templates
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="LLM Code Deployment API", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

github_service = GitHubService()


@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "LLM Code Deployment API is running", "version": "1.0.0"}


@app.post("/api/build")
async def build_app(request: TaskRequest, background_tasks: BackgroundTasks):
    """
    Main endpoint for building applications
    Accepts task requests and processes them asynchronously
    """
    try:
        # Verify secret
        if not await verify_secret(request.email, request.secret):
            raise HTTPException(status_code=401, detail="Invalid secret")
        
        logger.info(f"Processing build request for task: {request.task}, round: {request.round}")
        
        # Start the build process in the background
        background_tasks.add_task(
            process_build_request,
            request
        )
        
        # Return immediate response
        return {"status": "accepted", "message": "Build request accepted and processing"}
        
    except Exception as e:
        logger.error(f"Error in build endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/revise")
async def revise_app(request: TaskRequest, background_tasks: BackgroundTasks):
    """
    Endpoint for revising/updating applications (Round 2)
    """
    try:
        # Verify secret
        if not await verify_secret(request.email, request.secret):
            raise HTTPException(status_code=401, detail="Invalid secret")
        
        logger.info(f"Processing revision request for task: {request.task}, round: {request.round}")
        
        # Start the revision process in the background
        background_tasks.add_task(
            process_revision_request,
            request
        )
        
        # Return immediate response
        return {"status": "accepted", "message": "Revision request accepted and processing"}
        
    except Exception as e:
        logger.error(f"Error in revise endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/evaluate")
async def evaluation_endpoint(response: EvaluationResponse):
    """
    Endpoint to receive evaluation responses from students
    """
    try:
        logger.info(f"Received evaluation response for task: {response.task}")
        
        # Store the evaluation response (in a real system, this would go to a database)
        # For now, we'll just log it
        logger.info(f"Evaluation data: {response.dict()}")
        
        return {"status": "received", "message": "Evaluation response received"}
        
    except Exception as e:
        logger.error(f"Error in evaluation endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))


async def verify_secret(email: str, secret: str) -> bool:
    """Verify the student's secret"""
    from app.database import SessionLocal, StudentSecret
    
    db = SessionLocal()
    try:
        student_secret = db.query(StudentSecret).filter(StudentSecret.email == email).first()
        if student_secret:
            return student_secret.secret == secret
        return False
    finally:
        db.close()


async def process_build_request(request: TaskRequest):
    """Process a build request in the background"""
    try:
        logger.info(f"Starting build process for task: {request.task}")
        
        # Generate and deploy the application
        result = await github_service.create_repo_and_deploy(
            task_id=request.task,
            brief=request.brief,
            attachments=request.attachments,
            checks=request.checks
        )
        
        if result.success:
            # Send evaluation response
            evaluation_response = EvaluationResponse(
                email=request.email,
                task=request.task,
                round=request.round,
                nonce=request.nonce,
                repo_url=result.repo_url,
                commit_sha=result.commit_sha,
                pages_url=result.pages_url
            )
            
            await send_evaluation_response(evaluation_response, request.evaluation_url)
            logger.info(f"Successfully built and deployed app for task: {request.task}")
        else:
            logger.error(f"Failed to build app for task: {request.task}, error: {result.error}")
            
    except Exception as e:
        logger.error(f"Error processing build request: {e}")


async def process_revision_request(request: TaskRequest):
    """Process a revision request in the background"""
    try:
        logger.info(f"Starting revision process for task: {request.task}")
        
        # For revision, we need to find the existing repo URL
        # This would typically come from the database
        # For now, we'll construct it based on the task ID
        repo_name = f"llm-app-{request.task}"
        repo_url = f"https://github.com/{settings.github_username}/{repo_name}"
        
        # Update the repository
        result = await github_service.update_repo(
            repo_url=repo_url,
            brief=request.brief,
            attachments=request.attachments,
            checks=request.checks
        )
        
        if result.success:
            # Send evaluation response
            evaluation_response = EvaluationResponse(
                email=request.email,
                task=request.task,
                round=request.round,
                nonce=request.nonce,
                repo_url=result.repo_url,
                commit_sha=result.commit_sha,
                pages_url=result.pages_url
            )
            
            await send_evaluation_response(evaluation_response, request.evaluation_url)
            logger.info(f"Successfully revised app for task: {request.task}")
        else:
            logger.error(f"Failed to revise app for task: {request.task}, error: {result.error}")
            
    except Exception as e:
        logger.error(f"Error processing revision request: {e}")


async def send_evaluation_response(response: EvaluationResponse, evaluation_url: str):
    """Send evaluation response to the evaluation URL"""
    max_retries = 5
    retry_delay = 1
    
    for attempt in range(max_retries):
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                resp = await client.post(
                    evaluation_url,
                    json=response.dict(),
                    headers={"Content-Type": "application/json"}
                )
                
                if resp.status_code == 200:
                    logger.info(f"Successfully sent evaluation response on attempt {attempt + 1}")
                    return
                else:
                    logger.warning(f"Evaluation endpoint returned status {resp.status_code} on attempt {attempt + 1}")
                    
        except Exception as e:
            logger.warning(f"Failed to send evaluation response on attempt {attempt + 1}: {e}")
        
        if attempt < max_retries - 1:
            await asyncio.sleep(retry_delay)
            retry_delay *= 2  # Exponential backoff
    
    logger.error(f"Failed to send evaluation response after {max_retries} attempts")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=settings.host, port=settings.port)
