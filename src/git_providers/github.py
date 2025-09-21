"""GitHub provider implementation."""
import requests
from typing import List, Optional
from datetime import datetime
from ..models import PullRequest, FileChange, ServerType
from .base import BaseGitProvider


class GitHubProvider(BaseGitProvider):
    """GitHub API provider."""
    
    def __init__(self, base_url: str = "https://api.github.com", token: str = ""):
        """Initialize GitHub provider.
        
        Args:
            base_url: GitHub API base URL
            token: GitHub personal access token
        """
        super().__init__(base_url, token)
        self._session = requests.Session()
        self._session.headers.update(self._get_headers())
        self._session.headers['Authorization'] = f'token {self.token}'
    
    def get_pull_request(self, repo_owner: str, repo_name: str, pr_number: int) -> Optional[PullRequest]:
        """Fetch a pull request from GitHub.
        
        Args:
            repo_owner: Repository owner
            repo_name: Repository name
            pr_number: Pull request number
            
        Returns:
            PullRequest object or None if not found
        """
        try:
            url = f"{self.base_url}/repos/{repo_owner}/{repo_name}/pulls/{pr_number}"
            response = self._session.get(url)
            
            if response.status_code == 404:
                return None
            
            self._handle_api_error(response)
            data = response.json()
            
            # Get file changes
            files_changed = self.get_pull_request_files(repo_owner, repo_name, pr_number)
            
            return PullRequest(
                id=str(data['id']),
                number=data['number'],
                title=data['title'],
                description=data.get('body', ''),
                author=data['user']['login'],
                source_branch=data['head']['ref'],
                target_branch=data['base']['ref'],
                created_at=datetime.fromisoformat(data['created_at'].replace('Z', '+00:00')),
                updated_at=datetime.fromisoformat(data['updated_at'].replace('Z', '+00:00')),
                url=data['html_url'],
                server_type=ServerType.GITHUB,
                files_changed=files_changed,
                commits_count=data['commits'],
                state=data['state']
            )
            
        except Exception as e:
            print(f"Error fetching GitHub PR: {e}")
            return None
    
    def get_pull_request_files(self, repo_owner: str, repo_name: str, pr_number: int) -> List[FileChange]:
        """Get files changed in a GitHub pull request.
        
        Args:
            repo_owner: Repository owner
            repo_name: Repository name
            pr_number: Pull request number
            
        Returns:
            List of FileChange objects
        """
        try:
            url = f"{self.base_url}/repos/{repo_owner}/{repo_name}/pulls/{pr_number}/files"
            response = self._session.get(url)
            self._handle_api_error(response)
            
            files_data = response.json()
            files_changed = []
            
            for file_data in files_data:
                # Get file content for analysis
                content = None
                if file_data['status'] != 'removed':
                    content = self.get_file_content(
                        repo_owner, repo_name, 
                        file_data['filename'], 
                        f"refs/pull/{pr_number}/head"
                    )
                
                file_change = FileChange(
                    filename=file_data['filename'],
                    status=file_data['status'],
                    additions=file_data['additions'],
                    deletions=file_data['deletions'],
                    patch=file_data.get('patch'),
                    content=content
                )
                files_changed.append(file_change)
            
            return files_changed
            
        except Exception as e:
            print(f"Error fetching GitHub PR files: {e}")
            return []
    
    def get_file_content(self, repo_owner: str, repo_name: str, file_path: str, ref: str) -> Optional[str]:
        """Get content of a file from GitHub.
        
        Args:
            repo_owner: Repository owner
            repo_name: Repository name
            file_path: Path to the file
            ref: Git reference
            
        Returns:
            File content as string or None if not found
        """
        try:
            url = f"{self.base_url}/repos/{repo_owner}/{repo_name}/contents/{file_path}"
            params = {'ref': ref}
            response = self._session.get(url, params=params)
            
            if response.status_code == 404:
                return None
            
            self._handle_api_error(response)
            data = response.json()
            
            if data.get('encoding') == 'base64':
                import base64
                return base64.b64decode(data['content']).decode('utf-8', errors='ignore')
            
            return data.get('content', '')
            
        except Exception as e:
            print(f"Error fetching file content from GitHub: {e}")
            return None
    
    def post_review_comment(self, repo_owner: str, repo_name: str, pr_number: int, 
                          comment: str, file_path: Optional[str] = None, 
                          line_number: Optional[int] = None) -> bool:
        """Post a review comment on a GitHub pull request.
        
        Args:
            repo_owner: Repository owner
            repo_name: Repository name
            pr_number: Pull request number
            comment: Comment text
            file_path: File path for inline comments
            line_number: Line number for inline comments
            
        Returns:
            True if successful, False otherwise
        """
        try:
            if file_path and line_number:
                # Post inline comment
                url = f"{self.base_url}/repos/{repo_owner}/{repo_name}/pulls/{pr_number}/comments"
                data = {
                    'body': comment,
                    'path': file_path,
                    'line': line_number,
                    'side': 'RIGHT'
                }
            else:
                # Post general comment
                url = f"{self.base_url}/repos/{repo_owner}/{repo_name}/issues/{pr_number}/comments"
                data = {'body': comment}
            
            response = self._session.post(url, json=data)
            self._handle_api_error(response)
            return True
            
        except Exception as e:
            print(f"Error posting GitHub comment: {e}")
            return False
    
    def validate_connection(self) -> bool:
        """Validate the connection to GitHub.
        
        Returns:
            True if connection is valid, False otherwise
        """
        try:
            url = f"{self.base_url}/user"
            response = self._session.get(url)
            return response.status_code == 200
        except:
            return False
