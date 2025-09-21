"""Complexity analyzer using radon and custom metrics."""
import subprocess
import tempfile
import os
import json
import re
from typing import List, Dict, Any
from ..models import CodeIssue, FileChange, IssueType, IssueSeverity
from .base import BaseAnalyzer


class ComplexityAnalyzer(BaseAnalyzer):
    """Analyzer for code complexity metrics."""
    
    def __init__(self, config: Dict[str, Any] = None):
        """Initialize the complexity analyzer."""
        super().__init__(config)
        self.python_extensions = {'.py'}
        
        # Complexity thresholds
        self.complexity_thresholds = {
            'cyclomatic': {'low': 5, 'medium': 10, 'high': 15},
            'function_length': {'low': 20, 'medium': 50, 'high': 100},
            'class_length': {'low': 100, 'medium': 300, 'high': 500},
            'nesting_depth': {'low': 3, 'medium': 5, 'high': 7}
        }
    
    def analyze_file(self, file_change: FileChange) -> List[CodeIssue]:
        """Analyze a file for complexity issues.
        
        Args:
            file_change: FileChange object containing file info and content
            
        Returns:
            List of CodeIssue objects found in the file
        """
        if not file_change.content or file_change.status == 'removed':
            return []
        
        issues = []
        
        # Basic complexity analysis for all files
        issues.extend(self._analyze_basic_complexity(file_change))
        
        # Advanced analysis for Python files
        extension = self._get_file_extension(file_change.filename)
        if f'.{extension}' in self.python_extensions:
            issues.extend(self._run_radon(file_change))
        
        return issues
    
    def _analyze_basic_complexity(self, file_change: FileChange) -> List[CodeIssue]:
        """Basic complexity analysis for any file type.
        
        Args:
            file_change: FileChange object
            
        Returns:
            List of CodeIssue objects
        """
        issues = []
        lines = file_change.content.split('\n')
        
        # Track nesting depth
        current_depth = 0
        max_depth = 0
        function_start = None
        function_length = 0
        class_start = None
        class_length = 0
        
        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            
            # Count indentation for nesting depth
            if stripped:
                indent_level = len(line) - len(line.lstrip())
                # Approximate nesting depth (assuming 4 spaces per level)
                depth = indent_level // 4
                current_depth = depth
                max_depth = max(max_depth, depth)
                
                # Check for excessive nesting
                if depth > self.complexity_thresholds['nesting_depth']['high']:
                    issues.append(CodeIssue(
                        type=IssueType.COMPLEXITY,
                        severity=IssueSeverity.HIGH,
                        message=f"Excessive nesting depth ({depth} levels)",
                        file_path=file_change.filename,
                        line_number=i,
                        rule_id="excessive-nesting"
                    ))
            
            # Track function length (basic heuristic)
            if re.match(r'^\s*(def|function|func)\s+\w+', line):
                if function_start is not None:
                    self._check_function_length(issues, file_change.filename, function_start, function_length)
                function_start = i
                function_length = 1
            elif function_start is not None:
                if stripped and not stripped.startswith('#'):
                    function_length += 1
                if not stripped or (not line.startswith(' ') and not line.startswith('\t')):
                    self._check_function_length(issues, file_change.filename, function_start, function_length)
                    function_start = None
                    function_length = 0
            
            # Track class length (basic heuristic)
            if re.match(r'^\s*(class|struct)\s+\w+', line):
                if class_start is not None:
                    self._check_class_length(issues, file_change.filename, class_start, class_length)
                class_start = i
                class_length = 1
            elif class_start is not None:
                if stripped and not stripped.startswith('#'):
                    class_length += 1
                if not stripped or (not line.startswith(' ') and not line.startswith('\t')):
                    self._check_class_length(issues, file_change.filename, class_start, class_length)
                    class_start = None
                    class_length = 0
        
        # Check final function/class if file ends without blank line
        if function_start is not None:
            self._check_function_length(issues, file_change.filename, function_start, function_length)
        if class_start is not None:
            self._check_class_length(issues, file_change.filename, class_start, class_length)
        
        return issues
    
    def _check_function_length(self, issues: List[CodeIssue], filename: str, start_line: int, length: int):
        """Check if function length exceeds thresholds.
        
        Args:
            issues: List to append issues to
            filename: Name of the file
            start_line: Starting line of the function
            length: Length of the function in lines
        """
        thresholds = self.complexity_thresholds['function_length']
        
        if length > thresholds['high']:
            severity = IssueSeverity.HIGH
        elif length > thresholds['medium']:
            severity = IssueSeverity.MEDIUM
        elif length > thresholds['low']:
            severity = IssueSeverity.LOW
        else:
            return
        
        issues.append(CodeIssue(
            type=IssueType.COMPLEXITY,
            severity=severity,
            message=f"Function too long ({length} lines)",
            file_path=filename,
            line_number=start_line,
            rule_id="function-too-long",
            suggestion=f"Consider breaking this function into smaller functions. Current length: {length} lines."
        ))
    
    def _check_class_length(self, issues: List[CodeIssue], filename: str, start_line: int, length: int):
        """Check if class length exceeds thresholds.
        
        Args:
            issues: List to append issues to
            filename: Name of the file
            start_line: Starting line of the class
            length: Length of the class in lines
        """
        thresholds = self.complexity_thresholds['class_length']
        
        if length > thresholds['high']:
            severity = IssueSeverity.HIGH
        elif length > thresholds['medium']:
            severity = IssueSeverity.MEDIUM
        elif length > thresholds['low']:
            severity = IssueSeverity.LOW
        else:
            return
        
        issues.append(CodeIssue(
            type=IssueType.COMPLEXITY,
            severity=severity,
            message=f"Class too long ({length} lines)",
            file_path=filename,
            line_number=start_line,
            rule_id="class-too-long",
            suggestion=f"Consider breaking this class into smaller classes. Current length: {length} lines."
        ))
    
    def _run_radon(self, file_change: FileChange) -> List[CodeIssue]:
        """Run radon complexity analysis on Python file.
        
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
            # Run radon cyclomatic complexity
            result = subprocess.run([
                'radon', 'cc',
                '--json',
                temp_file_path
            ], capture_output=True, text=True, timeout=30)
            
            if result.stdout:
                radon_data = json.loads(result.stdout)
                
                for file_path, functions in radon_data.items():
                    for func_data in functions:
                        complexity = func_data.get('complexity', 0)
                        
                        if complexity > self.complexity_thresholds['cyclomatic']['high']:
                            severity = IssueSeverity.HIGH
                        elif complexity > self.complexity_thresholds['cyclomatic']['medium']:
                            severity = IssueSeverity.MEDIUM
                        elif complexity > self.complexity_thresholds['cyclomatic']['low']:
                            severity = IssueSeverity.LOW
                        else:
                            continue
                        
                        issue = CodeIssue(
                            type=IssueType.COMPLEXITY,
                            severity=severity,
                            message=f"High cyclomatic complexity ({complexity})",
                            file_path=file_change.filename,
                            line_number=func_data.get('lineno', 0),
                            rule_id="cyclomatic-complexity",
                            suggestion=f"Function '{func_data.get('name', 'unknown')}' has complexity {complexity}. Consider refactoring."
                        )
                        issues.append(issue)
                        
        except (subprocess.TimeoutExpired, json.JSONDecodeError, FileNotFoundError):
            # Radon not available or failed - basic analysis already done
            pass
        finally:
            # Clean up temporary file
            os.unlink(temp_file_path)
        
        return issues
    
    def get_score(self, issues: List[CodeIssue], lines_of_code: int) -> float:
        """Calculate complexity score.
        
        Args:
            issues: List of complexity issues found
            lines_of_code: Total lines of code analyzed
            
        Returns:
            Score from 0.0 to 10.0 (higher is better)
        """
        if lines_of_code == 0:
            return 10.0
        
        # Weight complexity issues
        penalty = 0
        for issue in issues:
            if issue.severity == IssueSeverity.CRITICAL:
                penalty += 3.0
            elif issue.severity == IssueSeverity.HIGH:
                penalty += 2.0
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
