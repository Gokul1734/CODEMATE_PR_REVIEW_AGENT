"""GitLab provider implementation."""
import requests
from typing import List, Optional
from datetime import datetime
from ..models import PullRequest, FileChange, ServerType
from .base import BaseGitProvider


class GitLabProvider(BaseGitProvider):
    """GitLab API provider."""
    
    def __init__(self, base_url: str = "https://gitlab.com", token: str = ""):
        """Initialize GitLab provider.
        
        Args:
            base_url: GitLab instance base URL
            token: GitLab personal access token
        """
        super().__init__(base_url, token)
        self._session = requests.Session()
        self._session.headers.update(self._get_headers())
        self._session.headers['Authorization'] = f'Bearer {self.token}'
        self.api_url = f"{self.base_url}/api/v4"
    
    def get_pull_request(self, repo_owner: str, repo_name: str, pr_number: int) -> Optional[PullRequest]:
        """Fetch a merge request from GitLab.
        
        Args:
            repo_owner: Project namespace/group
            repo_name: Project name
            pr_number: Merge request IID
            
        Returns:
            PullRequest object or None if not found
        """
        try:
            project_path = f"{repo_owner}/{repo_name}".replace('/', '%2F')
            url = f"{self.api_url}/projects/{project_path}/merge_requests/{pr_number}"
            response = self._session.get(url)
            
            if response.status_code == 404:
                return None
            
            self._handle_api_error(response)
            data = response.json()
            
            # Get file changes
            files_changed = self.get_pull_request_files(repo_owner, repo_name, pr_number)
            
            return PullRequest(
                id=str(data['id']),
                number=data['iid'],
                title=data['title'],
                description=data.get('description', ''),
                author=data['author']['username'],
                source_branch=data['source_branch'],
                target_branch=data['target_branch'],
                created_at=datetime.fromisoformat(data['created_at'].replace('Z', '+00:00')),
                updated_at=datetime.fromisoformat(data['updated_at'].replace('Z', '+00:00')),
                url=data['web_url'],
                server_type=ServerType.GITLAB,
                files_changed=files_changed,
                commits_count=0,  # Would need separate API call
                state=data['state']
            )
            
        except Exception as e:
            print(f"Error fetching GitLab MR: {e}")
            return None
    
    def get_pull_request_files(self, repo_owner: str, repo_name: str, pr_number: int) -> List[FileChange]:
        """Get files changed in a GitLab merge request.
        
        Args:
            repo_owner: Project namespace/group
            repo_name: Project name
            pr_number: Merge request IID
            
        Returns:
            List of FileChange objects
        """
        try:
            project_path = f"{repo_owner}/{repo_name}".replace('/', '%2F')
            url = f"{self.api_url}/projects/{project_path}/merge_requests/{pr_number}/changes"
            response = self._session.get(url)
            self._handle_api_error(response)
            
            data = response.json()
            files_changed = []
            
            for change in data.get('changes', []):
                # Determine status based on new_file and deleted_file flags
                if change.get('new_file', False):
                    status = 'added'
                elif change.get('deleted_file', False):
                    status = 'removed'
                else:
                    status = 'modified'
                
                # Get file content for analysis
                content = None
                if status != 'removed':
                    content = self.get_file_content(
                        repo_owner, repo_name,
                        change['new_path'],
                        data.get('sha', 'HEAD')
                    )
                
                file_change = FileChange(
                    filename=change.get('new_path', change.get('old_path', '')),
                    status=status,
                    additions=0,  # GitLab doesn't provide this directly
                    deletions=0,  # GitLab doesn't provide this directly
                    patch=change.get('diff'),
                    content=content
                )
                files_changed.append(file_change)
            
            return files_changed
            
        except Exception as e:
            print(f"Error fetching GitLab MR files: {e}")
            return []
    
    def get_file_content(self, repo_owner: str, repo_name: str, file_path: str, ref: str) -> Optional[str]:
        """Get content of a file from GitLab.
        
        Args:
            repo_owner: Project namespace/group
            repo_name: Project name
            file_path: Path to the file
            ref: Git reference
            
        Returns:
            File content as string or None if not found
        """
        try:
            project_path = f"{repo_owner}/{repo_name}".replace('/', '%2F')
            file_path_encoded = file_path.replace('/', '%2F')
            url = f"{self.api_url}/projects/{project_path}/repository/files/{file_path_encoded}"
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
            print(f"Error fetching file content from GitLab: {e}")
            return None
    
    def post_review_comment(self, repo_owner: str, repo_name: str, pr_number: int, 
                          comment: str, file_path: Optional[str] = None, 
                          line_number: Optional[int] = None) -> bool:
        """Post a review comment on a GitLab merge request.
        
        Args:
            repo_owner: Project namespace/group
            repo_name: Project name
            pr_number: Merge request IID
            comment: Comment text
            file_path: File path for inline comments
            line_number: Line number for inline comments
            
        Returns:
            True if successful, False otherwise
        """
        try:
            project_path = f"{repo_owner}/{repo_name}".replace('/', '%2F')
            
            if file_path and line_number:
                # Post inline comment (discussion)
                url = f"{self.api_url}/projects/{project_path}/merge_requests/{pr_number}/discussions"
                data = {
                    'body': comment,
                    'position': {
                        'position_type': 'text',
                        'new_path': file_path,
                        'new_line': line_number
                    }
                }
            else:
                # Post general note
                url = f"{self.api_url}/projects/{project_path}/merge_requests/{pr_number}/notes"
                data = {'body': comment}
            
            response = self._session.post(url, json=data)
            self._handle_api_error(response)
            return True
            
        except Exception as e:
            print(f"Error posting GitLab comment: {e}")
            return False
    
    def validate_connection(self) -> bool:
        """Validate the connection to GitLab.
        
        Returns:
            True if connection is valid, False otherwise
        """
        try:
            url = f"{self.api_url}/user"
            response = self._session.get(url)
            return response.status_code == 200
        except:
            return False
