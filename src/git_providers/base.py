"""Base class for git providers."""
from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any
from ..models import PullRequest, FileChange


class BaseGitProvider(ABC):
    """Abstract base class for git providers."""
    
    def __init__(self, base_url: str, token: str):
        """Initialize the provider.
        
        Args:
            base_url: Base URL for the git server API
            token: Authentication token
        """
        self.base_url = base_url.rstrip('/')
        self.token = token
        self._session = None
    
    @abstractmethod
    def get_pull_request(self, repo_owner: str, repo_name: str, pr_number: int) -> Optional[PullRequest]:
        """Fetch a pull request.
        
        Args:
            repo_owner: Repository owner/organization
            repo_name: Repository name
            pr_number: Pull request number
            
        Returns:
            PullRequest object or None if not found
        """
        pass
    
    @abstractmethod
    def get_pull_request_files(self, repo_owner: str, repo_name: str, pr_number: int) -> List[FileChange]:
        """Get files changed in a pull request.
        
        Args:
            repo_owner: Repository owner/organization
            repo_name: Repository name
            pr_number: Pull request number
            
        Returns:
            List of FileChange objects
        """
        pass
    
    @abstractmethod
    def get_file_content(self, repo_owner: str, repo_name: str, file_path: str, ref: str) -> Optional[str]:
        """Get content of a file at a specific ref.
        
        Args:
            repo_owner: Repository owner/organization
            repo_name: Repository name
            file_path: Path to the file
            ref: Git reference (branch, commit hash, etc.)
            
        Returns:
            File content as string or None if not found
        """
        pass
    
    @abstractmethod
    def post_review_comment(self, repo_owner: str, repo_name: str, pr_number: int, 
                          comment: str, file_path: Optional[str] = None, 
                          line_number: Optional[int] = None) -> bool:
        """Post a review comment on a pull request.
        
        Args:
            repo_owner: Repository owner/organization
            repo_name: Repository name
            pr_number: Pull request number
            comment: Comment text
            file_path: File path for inline comments
            line_number: Line number for inline comments
            
        Returns:
            True if successful, False otherwise
        """
        pass
    
    @abstractmethod
    def validate_connection(self) -> bool:
        """Validate the connection to the git server.
        
        Returns:
            True if connection is valid, False otherwise
        """
        pass
    
    def _get_headers(self) -> Dict[str, str]:
        """Get common headers for API requests.
        
        Returns:
            Dictionary of headers
        """
        return {
            'Accept': 'application/json',
            'Content-Type': 'application/json'
        }
    
    def _handle_api_error(self, response) -> None:
        """Handle API error responses.
        
        Args:
            response: HTTP response object
            
        Raises:
            Exception: If the response indicates an error
        """
        if response.status_code >= 400:
            error_msg = f"API request failed with status {response.status_code}"
            try:
                error_data = response.json()
                if 'message' in error_data:
                    error_msg += f": {error_data['message']}"
            except:
                error_msg += f": {response.text}"
            raise Exception(error_msg)
