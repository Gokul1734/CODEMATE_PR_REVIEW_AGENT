"""Data models for PR review agent."""
from typing import List, Dict, Optional, Any, Literal
from pydantic import BaseModel, Field
from datetime import datetime
from enum import Enum


class ServerType(str, Enum):
    """Supported git server types."""
    GITHUB = "github"
    GITLAB = "gitlab"
    BITBUCKET = "bitbucket"


class FileChange(BaseModel):
    """Represents a file change in a PR."""
    filename: str
    status: str  # added, modified, deleted
    additions: int = 0
    deletions: int = 0
    patch: Optional[str] = None
    content: Optional[str] = None


class PullRequest(BaseModel):
    """Represents a pull request."""
    id: str
    number: int
    title: str
    description: Optional[str] = None
    author: str
    source_branch: str
    target_branch: str
    created_at: datetime
    updated_at: datetime
    url: str
    server_type: ServerType
    files_changed: List[FileChange] = []
    commits_count: int = 0
    state: str = "open"


class IssueType(str, Enum):
    """Types of code issues."""
    BUG = "bug"
    SECURITY = "security"
    PERFORMANCE = "performance"
    STYLE = "style"
    COMPLEXITY = "complexity"
    MAINTAINABILITY = "maintainability"
    BEST_PRACTICE = "best_practice"


class IssueSeverity(str, Enum):
    """Severity levels for issues."""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class CodeIssue(BaseModel):
    """Represents a code issue found during review."""
    type: IssueType
    severity: IssueSeverity
    message: str
    file_path: str
    line_number: Optional[int] = None
    column: Optional[int] = None
    rule_id: Optional[str] = None
    suggestion: Optional[str] = None


class QualityMetrics(BaseModel):
    """Code quality metrics."""
    complexity_score: float = Field(ge=0, le=10)
    maintainability_score: float = Field(ge=0, le=10)
    security_score: float = Field(ge=0, le=10)
    style_score: float = Field(ge=0, le=10)
    performance_score: float = Field(ge=0, le=10)
    overall_score: float = Field(ge=0, le=10)
    lines_of_code: int = 0
    cyclomatic_complexity: float = 0
    test_coverage: Optional[float] = None


class ReviewComment(BaseModel):
    """Represents a review comment."""
    file_path: str
    line_number: Optional[int] = None
    message: str
    type: IssueType
    severity: IssueSeverity
    suggestion: Optional[str] = None


class PRReview(BaseModel):
    """Complete PR review results."""
    pr: PullRequest
    issues: List[CodeIssue] = []
    metrics: QualityMetrics
    comments: List[ReviewComment] = []
    summary: str = ""
    recommendations: List[str] = []
    ai_suggestions: List[str] = []
    reviewed_at: datetime = Field(default_factory=datetime.now)
    review_duration: Optional[float] = None  # in seconds


class ServerConfig(BaseModel):
    """Configuration for a git server."""
    enabled: bool = True
    base_url: str
    token: Optional[str] = None
    token_env: Optional[str] = None


class ReviewConfig(BaseModel):
    """Review configuration."""
    quality_checks: List[str] = ["complexity", "maintainability", "security", "style", "performance"]
    scoring: Dict[str, float] = {
        "complexity": 0.25,
        "maintainability": 0.25,
        "security": 0.30,
        "style": 0.10,
        "performance": 0.10
    }
    ai: Dict[str, Any] = {
        "enabled": True,
        "provider": "openai",
        "model": "gpt-4",
        "max_tokens": 2000,
        "temperature": 0.3
    }


class Config(BaseModel):
    """Main configuration model."""
    servers: Dict[str, ServerConfig]
    review: ReviewConfig
    output: Dict[str, Any] = {
        "format": "markdown",
        "include_scores": True,
        "include_suggestions": True,
        "inline_comments": True
    }
    patterns: Dict[str, List[str]] = {
        "include": ["*.py", "*.js", "*.ts", "*.java", "*.cpp", "*.c", "*.go", "*.rs"],
        "exclude": ["*.min.js", "*.bundle.js", "node_modules/*", "venv/*", "__pycache__/*", "*.pyc"]
    }
