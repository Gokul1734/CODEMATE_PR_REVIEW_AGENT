"""Base analyzer class."""
from abc import ABC, abstractmethod
from typing import List, Dict, Any
from ..models import CodeIssue, FileChange


class BaseAnalyzer(ABC):
    """Abstract base class for code analyzers."""
    
    def __init__(self, config: Dict[str, Any] = None):
        """Initialize the analyzer.
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or {}
    
    @abstractmethod
    def analyze_file(self, file_change: FileChange) -> List[CodeIssue]:
        """Analyze a single file for issues.
        
        Args:
            file_change: FileChange object containing file info and content
            
        Returns:
            List of CodeIssue objects found in the file
        """
        pass
    
    @abstractmethod
    def get_score(self, issues: List[CodeIssue], lines_of_code: int) -> float:
        """Calculate a quality score based on issues found.
        
        Args:
            issues: List of issues found
            lines_of_code: Total lines of code analyzed
            
        Returns:
            Score from 0.0 to 10.0 (higher is better)
        """
        pass
    
    def should_analyze_file(self, filename: str) -> bool:
        """Check if a file should be analyzed.
        
        Args:
            filename: Name of the file
            
        Returns:
            True if the file should be analyzed, False otherwise
        """
        # Default implementation - override in subclasses for specific file types
        return True
    
    def _count_lines_of_code(self, content: str) -> int:
        """Count lines of code (excluding empty lines and comments).
        
        Args:
            content: File content
            
        Returns:
            Number of lines of code
        """
        if not content:
            return 0
        
        lines = content.split('\n')
        loc = 0
        
        for line in lines:
            stripped = line.strip()
            if stripped and not stripped.startswith('#') and not stripped.startswith('//'):
                loc += 1
        
        return loc
    
    def _get_file_extension(self, filename: str) -> str:
        """Get file extension.
        
        Args:
            filename: Name of the file
            
        Returns:
            File extension (lowercase)
        """
        return filename.split('.')[-1].lower() if '.' in filename else ''
