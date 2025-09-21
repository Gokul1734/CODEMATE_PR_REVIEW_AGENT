"""Code quality analyzer using multiple tools."""
import subprocess
import tempfile
import os
import json
from typing import List, Dict, Any
from ..models import CodeIssue, FileChange, IssueType, IssueSeverity
from .base import BaseAnalyzer


class CodeQualityAnalyzer(BaseAnalyzer):
    """Analyzer for general code quality using pylint, flake8, etc."""
    
    def __init__(self, config: Dict[str, Any] = None):
        """Initialize the code quality analyzer."""
        super().__init__(config)
        self.python_extensions = {'.py'}
        self.javascript_extensions = {'.js', '.ts', '.jsx', '.tsx'}
        
    def analyze_file(self, file_change: FileChange) -> List[CodeIssue]:
        """Analyze a file for code quality issues.
        
        Args:
            file_change: FileChange object containing file info and content
            
        Returns:
            List of CodeIssue objects found in the file
        """
        if not file_change.content or file_change.status == 'removed':
            return []
        
        extension = self._get_file_extension(file_change.filename)
        
        if f'.{extension}' in self.python_extensions:
            return self._analyze_python_file(file_change)
        elif f'.{extension}' in self.javascript_extensions:
            return self._analyze_javascript_file(file_change)
        else:
            return self._analyze_generic_file(file_change)
    
    def _analyze_python_file(self, file_change: FileChange) -> List[CodeIssue]:
        """Analyze Python file using pylint and flake8.
        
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
            # Run pylint
            issues.extend(self._run_pylint(temp_file_path, file_change.filename))
            
            # Run flake8
            issues.extend(self._run_flake8(temp_file_path, file_change.filename))
            
        finally:
            # Clean up temporary file
            os.unlink(temp_file_path)
        
        return issues
    
    def _run_pylint(self, temp_file_path: str, original_filename: str) -> List[CodeIssue]:
        """Run pylint on a file.
        
        Args:
            temp_file_path: Path to temporary file
            original_filename: Original filename for reporting
            
        Returns:
            List of CodeIssue objects
        """
        issues = []
        
        try:
            result = subprocess.run([
                'pylint', 
                '--output-format=json',
                '--disable=C0114,C0115,C0116',  # Disable missing docstring warnings
                temp_file_path
            ], capture_output=True, text=True, timeout=30)
            
            if result.stdout:
                pylint_issues = json.loads(result.stdout)
                
                for issue in pylint_issues:
                    severity = self._map_pylint_severity(issue.get('type', 'info'))
                    issue_type = self._map_pylint_type(issue.get('symbol', ''))
                    
                    code_issue = CodeIssue(
                        type=issue_type,
                        severity=severity,
                        message=issue.get('message', ''),
                        file_path=original_filename,
                        line_number=issue.get('line', 0),
                        column=issue.get('column', 0),
                        rule_id=issue.get('symbol', '')
                    )
                    issues.append(code_issue)
                    
        except (subprocess.TimeoutExpired, json.JSONDecodeError, FileNotFoundError):
            # Pylint not available or failed
            pass
        
        return issues
    
    def _run_flake8(self, temp_file_path: str, original_filename: str) -> List[CodeIssue]:
        """Run flake8 on a file.
        
        Args:
            temp_file_path: Path to temporary file
            original_filename: Original filename for reporting
            
        Returns:
            List of CodeIssue objects
        """
        issues = []
        
        try:
            result = subprocess.run([
                'flake8',
                '--format=json',
                temp_file_path
            ], capture_output=True, text=True, timeout=30)
            
            if result.stdout:
                flake8_data = json.loads(result.stdout)
                
                for filename, file_issues in flake8_data.items():
                    for issue in file_issues:
                        severity = self._map_flake8_severity(issue.get('code', ''))
                        issue_type = self._map_flake8_type(issue.get('code', ''))
                        
                        code_issue = CodeIssue(
                            type=issue_type,
                            severity=severity,
                            message=issue.get('text', ''),
                            file_path=original_filename,
                            line_number=issue.get('line_number', 0),
                            column=issue.get('column_number', 0),
                            rule_id=issue.get('code', '')
                        )
                        issues.append(code_issue)
                        
        except (subprocess.TimeoutExpired, json.JSONDecodeError, FileNotFoundError):
            # Flake8 not available or failed - try basic analysis
            issues.extend(self._basic_python_analysis(temp_file_path, original_filename))
        
        return issues
    
    def _basic_python_analysis(self, temp_file_path: str, original_filename: str) -> List[CodeIssue]:
        """Basic Python analysis when tools are not available.
        
        Args:
            temp_file_path: Path to temporary file
            original_filename: Original filename for reporting
            
        Returns:
            List of CodeIssue objects
        """
        issues = []
        
        try:
            with open(temp_file_path, 'r') as f:
                lines = f.readlines()
            
            for i, line in enumerate(lines, 1):
                stripped = line.strip()
                
                # Check for common issues
                if len(line.rstrip()) > 120:
                    issues.append(CodeIssue(
                        type=IssueType.STYLE,
                        severity=IssueSeverity.LOW,
                        message="Line too long (>120 characters)",
                        file_path=original_filename,
                        line_number=i,
                        rule_id="line-too-long"
                    ))
                
                if 'print(' in stripped and not stripped.startswith('#'):
                    issues.append(CodeIssue(
                        type=IssueType.BEST_PRACTICE,
                        severity=IssueSeverity.LOW,
                        message="Consider using logging instead of print statements",
                        file_path=original_filename,
                        line_number=i,
                        rule_id="print-statement"
                    ))
                
                if 'TODO' in stripped or 'FIXME' in stripped:
                    issues.append(CodeIssue(
                        type=IssueType.MAINTAINABILITY,
                        severity=IssueSeverity.INFO,
                        message="TODO/FIXME comment found",
                        file_path=original_filename,
                        line_number=i,
                        rule_id="todo-comment"
                    ))
                    
        except Exception:
            pass
        
        return issues
    
    def _analyze_javascript_file(self, file_change: FileChange) -> List[CodeIssue]:
        """Analyze JavaScript/TypeScript file.
        
        Args:
            file_change: FileChange object
            
        Returns:
            List of CodeIssue objects
        """
        # Basic JavaScript analysis - could be extended with ESLint
        return self._analyze_generic_file(file_change)
    
    def _analyze_generic_file(self, file_change: FileChange) -> List[CodeIssue]:
        """Generic file analysis for any file type.
        
        Args:
            file_change: FileChange object
            
        Returns:
            List of CodeIssue objects
        """
        issues = []
        lines = file_change.content.split('\n')
        
        for i, line in enumerate(lines, 1):
            # Check for very long lines
            if len(line.rstrip()) > 200:
                issues.append(CodeIssue(
                    type=IssueType.STYLE,
                    severity=IssueSeverity.LOW,
                    message="Very long line (>200 characters)",
                    file_path=file_change.filename,
                    line_number=i,
                    rule_id="line-too-long"
                ))
            
            # Check for trailing whitespace
            if line.rstrip() != line.rstrip('\r\n'):
                issues.append(CodeIssue(
                    type=IssueType.STYLE,
                    severity=IssueSeverity.LOW,
                    message="Trailing whitespace",
                    file_path=file_change.filename,
                    line_number=i,
                    rule_id="trailing-whitespace"
                ))
        
        return issues
    
    def get_score(self, issues: List[CodeIssue], lines_of_code: int) -> float:
        """Calculate code quality score.
        
        Args:
            issues: List of issues found
            lines_of_code: Total lines of code analyzed
            
        Returns:
            Score from 0.0 to 10.0 (higher is better)
        """
        if lines_of_code == 0:
            return 10.0
        
        # Weight issues by severity
        penalty = 0
        for issue in issues:
            if issue.severity == IssueSeverity.CRITICAL:
                penalty += 2.0
            elif issue.severity == IssueSeverity.HIGH:
                penalty += 1.5
            elif issue.severity == IssueSeverity.MEDIUM:
                penalty += 1.0
            elif issue.severity == IssueSeverity.LOW:
                penalty += 0.5
            else:  # INFO
                penalty += 0.1
        
        # Normalize by lines of code
        normalized_penalty = penalty / max(lines_of_code / 100, 1)
        
        # Calculate score (10 is perfect, 0 is worst)
        score = max(0.0, 10.0 - normalized_penalty)
        return round(score, 2)
    
    def _map_pylint_severity(self, pylint_type: str) -> IssueSeverity:
        """Map pylint message type to severity.
        
        Args:
            pylint_type: Pylint message type
            
        Returns:
            IssueSeverity enum value
        """
        mapping = {
            'error': IssueSeverity.HIGH,
            'warning': IssueSeverity.MEDIUM,
            'refactor': IssueSeverity.LOW,
            'convention': IssueSeverity.LOW,
            'info': IssueSeverity.INFO
        }
        return mapping.get(pylint_type, IssueSeverity.MEDIUM)
    
    def _map_pylint_type(self, symbol: str) -> IssueType:
        """Map pylint symbol to issue type.
        
        Args:
            symbol: Pylint symbol
            
        Returns:
            IssueType enum value
        """
        if 'security' in symbol.lower():
            return IssueType.SECURITY
        elif 'complexity' in symbol.lower() or 'too-many' in symbol:
            return IssueType.COMPLEXITY
        elif 'style' in symbol.lower() or 'format' in symbol.lower():
            return IssueType.STYLE
        elif 'performance' in symbol.lower():
            return IssueType.PERFORMANCE
        else:
            return IssueType.BEST_PRACTICE
    
    def _map_flake8_severity(self, code: str) -> IssueSeverity:
        """Map flake8 error code to severity.
        
        Args:
            code: Flake8 error code
            
        Returns:
            IssueSeverity enum value
        """
        if code.startswith('E9') or code.startswith('F'):
            return IssueSeverity.HIGH
        elif code.startswith('E') or code.startswith('W'):
            return IssueSeverity.MEDIUM
        else:
            return IssueSeverity.LOW
    
    def _map_flake8_type(self, code: str) -> IssueType:
        """Map flake8 error code to issue type.
        
        Args:
            code: Flake8 error code
            
        Returns:
            IssueType enum value
        """
        if code.startswith('F'):
            return IssueType.BUG
        elif code.startswith('E'):
            return IssueType.STYLE
        elif code.startswith('W'):
            return IssueType.STYLE
        else:
            return IssueType.BEST_PRACTICE
