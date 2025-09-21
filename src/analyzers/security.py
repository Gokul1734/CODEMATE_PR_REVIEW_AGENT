"""Security analyzer using bandit and custom rules."""
import subprocess
import tempfile
import os
import json
import re
from typing import List, Dict, Any
from ..models import CodeIssue, FileChange, IssueType, IssueSeverity
from .base import BaseAnalyzer


class SecurityAnalyzer(BaseAnalyzer):
    """Analyzer for security vulnerabilities."""
    
    def __init__(self, config: Dict[str, Any] = None):
        """Initialize the security analyzer."""
        super().__init__(config)
        self.python_extensions = {'.py'}
        
        # Common security patterns
        self.security_patterns = {
            'hardcoded_password': {
                'pattern': r'(?i)(password|pwd|pass)\s*=\s*["\'][^"\']{3,}["\']',
                'message': 'Possible hardcoded password detected',
                'severity': IssueSeverity.HIGH
            },
            'sql_injection': {
                'pattern': r'(?i)(execute|query|cursor)\s*\(\s*["\'].*%s.*["\']',
                'message': 'Possible SQL injection vulnerability',
                'severity': IssueSeverity.CRITICAL
            },
            'command_injection': {
                'pattern': r'(?i)(os\.system|subprocess\.call|subprocess\.run|eval|exec)\s*\(',
                'message': 'Potential command injection risk',
                'severity': IssueSeverity.HIGH
            },
            'weak_crypto': {
                'pattern': r'(?i)(md5|sha1|des|rc4)',
                'message': 'Weak cryptographic algorithm detected',
                'severity': IssueSeverity.MEDIUM
            },
            'debug_mode': {
                'pattern': r'(?i)debug\s*=\s*true',
                'message': 'Debug mode enabled in production code',
                'severity': IssueSeverity.MEDIUM
            },
            'api_key_exposure': {
                'pattern': r'(?i)(api_key|apikey|secret_key|access_token)\s*=\s*["\'][^"\']{10,}["\']',
                'message': 'Possible API key or secret exposure',
                'severity': IssueSeverity.HIGH
            }
        }
    
    def analyze_file(self, file_change: FileChange) -> List[CodeIssue]:
        """Analyze a file for security issues.
        
        Args:
            file_change: FileChange object containing file info and content
            
        Returns:
            List of CodeIssue objects found in the file
        """
        if not file_change.content or file_change.status == 'removed':
            return []
        
        issues = []
        
        # Run pattern-based analysis first
        issues.extend(self._analyze_patterns(file_change))
        
        # Run bandit for Python files
        extension = self._get_file_extension(file_change.filename)
        if f'.{extension}' in self.python_extensions:
            issues.extend(self._run_bandit(file_change))
        
        return issues
    
    def _analyze_patterns(self, file_change: FileChange) -> List[CodeIssue]:
        """Analyze file content using regex patterns.
        
        Args:
            file_change: FileChange object
            
        Returns:
            List of CodeIssue objects
        """
        issues = []
        lines = file_change.content.split('\n')
        
        for i, line in enumerate(lines, 1):
            for pattern_name, pattern_info in self.security_patterns.items():
                if re.search(pattern_info['pattern'], line):
                    issue = CodeIssue(
                        type=IssueType.SECURITY,
                        severity=pattern_info['severity'],
                        message=pattern_info['message'],
                        file_path=file_change.filename,
                        line_number=i,
                        rule_id=pattern_name
                    )
                    issues.append(issue)
        
        return issues
    
    def _run_bandit(self, file_change: FileChange) -> List[CodeIssue]:
        """Run bandit security scanner on Python file.
        
        Args:
            file_change: FileChange object
            
        Returns:
            List of CodeIssue objects
        """
        issues = []
        
        # Create temporary file
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as temp_file:
            temp_file.write(file_change.content)
            temp_file_path = temp_file.name
        
        try:
            result = subprocess.run([
                'bandit',
                '-f', 'json',
                '-q',  # Quiet mode
                temp_file_path
            ], capture_output=True, text=True, timeout=30)
            
            if result.stdout:
                bandit_data = json.loads(result.stdout)
                
                for result_item in bandit_data.get('results', []):
                    severity = self._map_bandit_severity(result_item.get('issue_severity', 'LOW'))
                    
                    issue = CodeIssue(
                        type=IssueType.SECURITY,
                        severity=severity,
                        message=result_item.get('issue_text', ''),
                        file_path=file_change.filename,
                        line_number=result_item.get('line_number', 0),
                        rule_id=result_item.get('test_id', ''),
                        suggestion=result_item.get('issue_text', '')
                    )
                    issues.append(issue)
                    
        except (subprocess.TimeoutExpired, json.JSONDecodeError, FileNotFoundError):
            # Bandit not available or failed - patterns already analyzed
            pass
        finally:
            # Clean up temporary file
            os.unlink(temp_file_path)
        
        return issues
    
    def get_score(self, issues: List[CodeIssue], lines_of_code: int) -> float:
        """Calculate security score.
        
        Args:
            issues: List of security issues found
            lines_of_code: Total lines of code analyzed
            
        Returns:
            Score from 0.0 to 10.0 (higher is better)
        """
        if lines_of_code == 0:
            return 10.0
        
        # Weight security issues heavily
        penalty = 0
        for issue in issues:
            if issue.severity == IssueSeverity.CRITICAL:
                penalty += 5.0
            elif issue.severity == IssueSeverity.HIGH:
                penalty += 3.0
            elif issue.severity == IssueSeverity.MEDIUM:
                penalty += 1.5
            elif issue.severity == IssueSeverity.LOW:
                penalty += 0.5
            else:  # INFO
                penalty += 0.1
        
        # Normalize by lines of code
        normalized_penalty = penalty / max(lines_of_code / 100, 1)
        
        # Calculate score (10 is perfect, 0 is worst)
        score = max(0.0, 10.0 - normalized_penalty)
        return round(score, 2)
    
    def _map_bandit_severity(self, bandit_severity: str) -> IssueSeverity:
        """Map bandit severity to our severity enum.
        
        Args:
            bandit_severity: Bandit severity level
            
        Returns:
            IssueSeverity enum value
        """
        mapping = {
            'HIGH': IssueSeverity.HIGH,
            'MEDIUM': IssueSeverity.MEDIUM,
            'LOW': IssueSeverity.LOW
        }
        return mapping.get(bandit_severity.upper(), IssueSeverity.MEDIUM)
