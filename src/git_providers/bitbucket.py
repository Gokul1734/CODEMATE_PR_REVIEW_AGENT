"""Bitbucket provider implementation."""
import requests
from typing import List, Optional
from datetime import datetime
from ..models import PullRequest, FileChange, ServerType
from .base import BaseGitProvider


class BitbucketProvider(BaseGitProvider):
    """Bitbucket API provider."""
    
    def __init__(self, base_url: str = "https://api.bitbucket.org/2.0", token: str = ""):
        """Initialize Bitbucket provider.
        
        Args:
            base_url: Bitbucket API base URL
            token: Bitbucket app password or access token
        """
        super().__init__(base_url, token)
        self._session = requests.Session()
        self._session.headers.update(self._get_headers())
        self._session.headers['Authorization'] = f'Bearer {self.token}'
    
    def get_pull_request(self, repo_owner: str, repo_name: str, pr_number: int) -> Optional[PullRequest]:
        """Fetch a pull request from Bitbucket.
        
        Args:
            repo_owner: Repository owner/workspace
            repo_name: Repository name
            pr_number: Pull request ID
            
        Returns:
            PullRequest object or None if not found
        """
        try:
            url = f"{self.base_url}/repositories/{repo_owner}/{repo_name}/pullrequests/{pr_number}"
            response = self._session.get(url)
            
            if response.status_code == 404:
                return None
            
            self._handle_api_error(response)
            data = response.json()
            
            # Get file changes
            files_changed = self.get_pull_request_files(repo_owner, repo_name, pr_number)
            
            return PullRequest(
                id=str(data['id']),
                number=data['id'],
                title=data['title'],
                description=data.get('description', ''),
                author=data['author']['username'],
                source_branch=data['source']['branch']['name'],
                target_branch=data['destination']['branch']['name'],
                created_at=datetime.fromisoformat(data['created_on'].replace('Z', '+00:00')),
                updated_at=datetime.fromisoformat(data['updated_on'].replace('Z', '+00:00')),
                url=data['links']['html']['href'],
                server_type=ServerType.BITBUCKET,
                files_changed=files_changed,
                commits_count=0,  # Would need separate API call
                state=data['state']
            )
            
        except Exception as e:
            print(f"Error fetching Bitbucket PR: {e}")
            return None
    
    def get_pull_request_files(self, repo_owner: str, repo_name: str, pr_number: int) -> List[FileChange]:
        """Get files changed in a Bitbucket pull request.
        
        Args:
            repo_owner: Repository owner/workspace
            repo_name: Repository name
            pr_number: Pull request ID
            
        Returns:
            List of FileChange objects
        """
        try:
            url = f"{self.base_url}/repositories/{repo_owner}/{repo_name}/pullrequests/{pr_number}/diffstat"
            response = self._session.get(url)
            self._handle_api_error(response)
            
            data = response.json()
            files_changed = []
            
            for file_data in data.get('values', []):
                # Determine status
                status = file_data.get('status', 'modified')
                if status == 'added':
                    status = 'added'
                elif status == 'removed':
                    status = 'removed'
                else:
                    status = 'modified'
                
                # Get file content for analysis
                content = None
                if status != 'removed':
                    # Get the source branch commit hash
                    pr_data = self._get_pr_data(repo_owner, repo_name, pr_number)
                    if pr_data:
                        source_commit = pr_data['source']['commit']['hash']
                        content = self.get_file_content(
                            repo_owner, repo_name,
                            file_data.get('new', {}).get('path', file_data.get('old', {}).get('path', '')),
                            source_commit
                        )
                
                file_change = FileChange(
                    filename=file_data.get('new', {}).get('path', file_data.get('old', {}).get('path', '')),
                    status=status,
                    additions=file_data.get('lines_added', 0),
                    deletions=file_data.get('lines_removed', 0),
                    patch=None,  # Bitbucket doesn't provide patch in diffstat
                    content=content
                )
                files_changed.append(file_change)
            
            return files_changed
            
        except Exception as e:
            print(f"Error fetching Bitbucket PR files: {e}")
            return []
    
    def _get_pr_data(self, repo_owner: str, repo_name: str, pr_number: int) -> Optional[dict]:
        """Get PR data for internal use.
        
        Args:
            repo_owner: Repository owner/workspace
            repo_name: Repository name
            pr_number: Pull request ID
            
        Returns:
            PR data dictionary or None
        """
        try:
            url = f"{self.base_url}/repositories/{repo_owner}/{repo_name}/pullrequests/{pr_number}"
            response = self._session.get(url)
            if response.status_code == 200:
                return response.json()
            return None
        except:
            return None
    
    def get_file_content(self, repo_owner: str, repo_name: str, file_path: str, ref: str) -> Optional[str]:
        """Get content of a file from Bitbucket.
        
        Args:
            repo_owner: Repository owner/workspace
            repo_name: Repository name
            file_path: Path to the file
            ref: Git reference (commit hash)
            
        Returns:
            File content as string or None if not found
        """
        try:
            url = f"{self.base_url}/repositories/{repo_owner}/{repo_name}/src/{ref}/{file_path}"
            response = self._session.get(url)
            
            if response.status_code == 404:
                return None
            
            self._handle_api_error(response)
            return response.text
            
        except Exception as e:
            print(f"Error fetching file content from Bitbucket: {e}")
            return None
    
    def post_review_comment(self, repo_owner: str, repo_name: str, pr_number: int, 
                          comment: str, file_path: Optional[str] = None, 
                          line_number: Optional[int] = None) -> bool:
        """Post a review comment on a Bitbucket pull request.
        
        Args:
            repo_owner: Repository owner/workspace
            repo_name: Repository name
            pr_number: Pull request ID
            comment: Comment text
            file_path: File path for inline comments
            line_number: Line number for inline comments
            
        Returns:
            True if successful, False otherwise
        """
        try:
            url = f"{self.base_url}/repositories/{repo_owner}/{repo_name}/pullrequests/{pr_number}/comments"
            
            data = {'content': {'raw': comment}}
            
            if file_path and line_number:
                # Add inline comment data
                data['inline'] = {
                    'path': file_path,
                    'to': line_number
                }
            
            response = self._session.post(url, json=data)
            self._handle_api_error(response)
            return True
            
        except Exception as e:
            print(f"Error posting Bitbucket comment: {e}")
            return False
    
    def validate_connection(self) -> bool:
        """Validate the connection to Bitbucket.
        
        Returns:
            True if connection is valid, False otherwise
        """
        try:
            url = f"{self.base_url}/user"
            response = self._session.get(url)
            return response.status_code == 200
        except:
            return False
