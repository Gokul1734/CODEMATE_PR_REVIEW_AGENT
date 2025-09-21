#!/usr/bin/env python3
"""
FastAPI Backend for PR Review Agent
Provides REST API endpoints for the frontend to interact with the Python analyzer.
"""

import os
import sys
import asyncio
import json
from datetime import datetime
from typing import List, Dict, Any, Optional
from fastapi import FastAPI, HTTPException, BackgroundTasks, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import uvicorn

# Add src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from src.config_loader import ConfigLoader
from src.pr_analyzer import PRAnalyzer
from src.models import PRReview, PullRequest, CodeIssue


# Pydantic models for API
class AnalyzeRequest(BaseModel):
    server_type: str
    repo_owner: str
    repo_name: str
    pr_number: int
    ai_enabled: bool = False


class AnalysisStatus(BaseModel):
    id: str
    status: str  # "pending", "analyzing", "completed", "failed"
    progress: int  # 0-100
    message: str
    started_at: datetime
    completed_at: Optional[datetime] = None


class PRSummary(BaseModel):
    id: str
    repository: str
    pr_number: int
    pr_title: str
    author: str
    status: str
    score: float
    summary: str
    timestamp: datetime
    comments_count: int


class DetailedReview(BaseModel):
    id: str
    repository: str
    pr_number: int
    pr_title: str
    author: str
    status: str
    score: float
    summary: str
    timestamp: datetime
    comments: List[Dict[str, Any]]
    metrics: Dict[str, Any]
    recommendations: List[str]
    ai_suggestions: List[str]


# Global state management
analysis_jobs = {}
completed_reviews = {}
analyzer_instance = None


def get_analyzer():
    """Get or create analyzer instance."""
    global analyzer_instance
    if analyzer_instance is None:
        config_loader = ConfigLoader('../config.yaml')
        config = config_loader.load_config()
        analyzer_instance = PRAnalyzer(config.dict())
    return analyzer_instance


# FastAPI app initialization
app = FastAPI(
    title="PR Review Agent API",
    description="REST API for AI-powered pull request analysis",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "timestamp": datetime.now()}


@app.get("/api/reviews", response_model=List[PRSummary])
async def get_reviews():
    """Get all completed reviews."""
    reviews = []
    for review_id, review_data in completed_reviews.items():
        review = review_data["review"]
        reviews.append(PRSummary(
            id=review_id,
            repository=f"{review.pr.author}/{review.pr.source_branch}",  # Simplified
            pr_number=review.pr.number,
            pr_title=review.pr.title,
            author=review.pr.author,
            status=_get_status_from_score(review.metrics.overall_score),
            score=review.metrics.overall_score,
            summary=review.summary[:200] + "..." if len(review.summary) > 200 else review.summary,
            timestamp=review.reviewed_at,
            comments_count=len(review.comments)
        ))
    
    # Sort by timestamp (newest first)
    reviews.sort(key=lambda x: x.timestamp, reverse=True)
    return reviews


@app.get("/api/reviews/{review_id}", response_model=DetailedReview)
async def get_review_details(review_id: str):
    """Get detailed review information."""
    if review_id not in completed_reviews:
        raise HTTPException(status_code=404, detail="Review not found")
    
    review_data = completed_reviews[review_id]
    review = review_data["review"]
    
    # Convert comments to frontend format
    comments = []
    for comment in review.comments:
        comments.append({
            "file": comment.file_path,
            "line": comment.line_number,
            "type": comment.type.value.title(),
            "commentText": comment.message
        })
    
    return DetailedReview(
        id=review_id,
        repository=f"{review.pr.author}/{review.pr.source_branch}",
        pr_number=review.pr.number,
        pr_title=review.pr.title,
        author=review.pr.author,
        status=_get_status_from_score(review.metrics.overall_score),
        score=review.metrics.overall_score,
        summary=review.summary,
        timestamp=review.reviewed_at,
        comments=comments,
        metrics={
            "overall_score": review.metrics.overall_score,
            "security_score": review.metrics.security_score,
            "complexity_score": review.metrics.complexity_score,
            "maintainability_score": review.metrics.maintainability_score,
            "style_score": review.metrics.style_score,
            "performance_score": review.metrics.performance_score,
            "lines_of_code": review.metrics.lines_of_code
        },
        recommendations=review.recommendations,
        ai_suggestions=review.ai_suggestions
    )


@app.post("/api/analyze")
async def analyze_pr(request: AnalyzeRequest, background_tasks: BackgroundTasks):
    """Start PR analysis."""
    # Generate unique job ID
    job_id = f"pr-{request.server_type}-{request.repo_owner}-{request.repo_name}-{request.pr_number}-{int(datetime.now().timestamp())}"
    
    # Initialize job status
    analysis_jobs[job_id] = AnalysisStatus(
        id=job_id,
        status="pending",
        progress=0,
        message="Analysis queued",
        started_at=datetime.now()
    )
    
    # Start background analysis
    background_tasks.add_task(
        run_analysis,
        job_id,
        request.server_type,
        request.repo_owner,
        request.repo_name,
        request.pr_number,
        request.ai_enabled
    )
    
    return {"job_id": job_id, "status": "started"}


@app.get("/api/analyze/{job_id}/status", response_model=AnalysisStatus)
async def get_analysis_status(job_id: str):
    """Get analysis job status."""
    if job_id not in analysis_jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    return analysis_jobs[job_id]


@app.delete("/api/reviews/{review_id}")
async def delete_review(review_id: str):
    """Delete a review."""
    if review_id not in completed_reviews:
        raise HTTPException(status_code=404, detail="Review not found")
    
    del completed_reviews[review_id]
    return {"message": "Review deleted successfully"}


@app.get("/api/stats")
async def get_stats():
    """Get dashboard statistics."""
    reviews = list(completed_reviews.values())
    if not reviews:
        return {
            "total": 0,
            "average_score": 0,
            "approved": 0,
            "approval_rate": 0
        }
    
    total = len(reviews)
    scores = [r["review"].metrics.overall_score for r in reviews]
    average_score = sum(scores) / len(scores)
    approved = len([r for r in reviews if r["review"].metrics.overall_score >= 7.0])
    approval_rate = (approved / total) * 100
    
    return {
        "total": total,
        "average_score": round(average_score, 2),
        "approved": approved,
        "approval_rate": round(approval_rate, 1)
    }


async def run_analysis(job_id: str, server_type: str, repo_owner: str, 
                      repo_name: str, pr_number: int, ai_enabled: bool):
    """Run PR analysis in background."""
    try:
        # Update status
        analysis_jobs[job_id].status = "analyzing"
        analysis_jobs[job_id].progress = 10
        analysis_jobs[job_id].message = "Initializing analyzer..."
        
        # Get analyzer
        analyzer = get_analyzer()
        
        # Enable AI if requested
        if ai_enabled:
            analyzer.config["review"]["ai"]["enabled"] = True
        
        analysis_jobs[job_id].progress = 30
        analysis_jobs[job_id].message = f"Fetching PR #{pr_number}..."
        
        # Run analysis
        review = analyzer.analyze_pr(server_type, repo_owner, repo_name, pr_number)
        
        if review:
            analysis_jobs[job_id].progress = 90
            analysis_jobs[job_id].message = "Generating report..."
            
            # Store completed review
            completed_reviews[job_id] = {
                "review": review,
                "created_at": datetime.now()
            }
            
            # Update job status
            analysis_jobs[job_id].status = "completed"
            analysis_jobs[job_id].progress = 100
            analysis_jobs[job_id].message = "Analysis completed successfully"
            analysis_jobs[job_id].completed_at = datetime.now()
        else:
            analysis_jobs[job_id].status = "failed"
            analysis_jobs[job_id].message = "Failed to analyze PR"
            
    except Exception as e:
        analysis_jobs[job_id].status = "failed"
        analysis_jobs[job_id].message = f"Analysis failed: {str(e)}"


def _get_status_from_score(score: float) -> str:
    """Convert score to status."""
    if score >= 8.0:
        return "Approved"
    elif score >= 6.0:
        return "Pending"
    else:
        return "Changes Requested"


# Load sample data on startup
@app.on_event("startup")
async def startup_event():
    """Load sample data on startup."""
    # Add some sample completed reviews for demo
    sample_reviews = [
        {
            "server_type": "github",
            "repo_owner": "acme-corp",
            "repo_name": "frontend-app",
            "pr_number": 101,
            "score": 9.2,
            "title": "Feat: Add user authentication flow"
        },
        {
            "server_type": "github", 
            "repo_owner": "acme-corp",
            "repo_name": "backend-service",
            "pr_number": 234,
            "score": 4.5,
            "title": "Fix: Resolve race condition in data processing"
        }
    ]
    
    # Create mock reviews (this would normally come from actual analysis)
    # For now, we'll leave this empty and let users trigger real analyses


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
