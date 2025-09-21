"""Performance analyzer for detecting potential performance issues."""
import re
from typing import List, Dict, Any
from ..models import CodeIssue, FileChange, IssueType, IssueSeverity
from .base import BaseAnalyzer


class PerformanceAnalyzer(BaseAnalyzer):
    """Analyzer for performance-related issues."""
    
    def __init__(self, config: Dict[str, Any] = None):
        """Initialize the performance analyzer."""
        super().__init__(config)
        
        # Performance anti-patterns
        self.performance_patterns = {
            'python': {
                'list_comprehension_vs_loop': {
                    'pattern': r'for\s+\w+\s+in\s+.*:\s*\n\s*.*\.append\(',
                    'message': 'Consider using list comprehension instead of loop with append',
                    'severity': IssueSeverity.LOW,
                    'suggestion': 'Use [expr for item in iterable] instead of for loop with append'
                },
                'string_concatenation_loop': {
                    'pattern': r'for\s+.*:\s*\n\s*.*\+\=.*str',
                    'message': 'String concatenation in loop can be inefficient',
                    'severity': IssueSeverity.MEDIUM,
                    'suggestion': 'Use join() or f-strings for better performance'
                },
                'inefficient_membership_test': {
                    'pattern': r'\w+\s+in\s+\[.*\]',
                    'message': 'Membership test on list is O(n), consider using set',
                    'severity': IssueSeverity.LOW,
                    'suggestion': 'Use set for membership tests: item in {set_items}'
                },
                'global_variable_access': {
                    'pattern': r'global\s+\w+',
                    'message': 'Global variable access can impact performance',
                    'severity': IssueSeverity.LOW,
                    'suggestion': 'Consider passing variables as parameters'
                },
                'unnecessary_lambda': {
                    'pattern': r'lambda\s+\w+:\s*\w+\.\w+\(\w+\)',
                    'message': 'Lambda can be replaced with method reference',
                    'severity': IssueSeverity.LOW
                },
                'dict_get_vs_exception': {
                    'pattern': r'try:\s*\n\s*.*\[.*\]\s*\n\s*except\s+KeyError:',
                    'message': 'Consider using dict.get() instead of try/except for key access',
                    'severity': IssueSeverity.LOW
                }
            },
            'javascript': {
                'inefficient_dom_query': {
                    'pattern': r'document\.getElementById\(.*\).*document\.getElementById\(.*\)',
                    'message': 'Multiple DOM queries for same element',
                    'severity': IssueSeverity.MEDIUM,
                    'suggestion': 'Cache DOM element references'
                },
                'sync_ajax': {
                    'pattern': r'async:\s*false',
                    'message': 'Synchronous AJAX calls block the UI',
                    'severity': IssueSeverity.HIGH,
                    'suggestion': 'Use asynchronous AJAX calls'
                },
                'inefficient_loop': {
                    'pattern': r'for\s*\(\s*var\s+\w+\s*=\s*0;\s*\w+\s*<\s*.*\.length',
                    'message': 'Accessing length property in loop condition',
                    'severity': IssueSeverity.LOW,
                    'suggestion': 'Cache array length outside loop'
                }
            },
            'general': {
                'nested_loops': {
                    'pattern': r'for\s+.*:\s*\n.*for\s+.*:',
                    'message': 'Nested loops can have O(n²) complexity',
                    'severity': IssueSeverity.MEDIUM,
                    'suggestion': 'Consider algorithmic improvements or data structure changes'
                },
                'regex_in_loop': {
                    'pattern': r'for\s+.*:\s*\n.*re\.(match|search|findall)',
                    'message': 'Regex compilation in loop is inefficient',
                    'severity': IssueSeverity.MEDIUM,
                    'suggestion': 'Compile regex outside loop using re.compile()'
                },
                'database_query_in_loop': {
                    'pattern': r'for\s+.*:\s*\n.*(SELECT|INSERT|UPDATE|DELETE)',
                    'message': 'Database query inside loop (N+1 problem)',
                    'severity': IssueSeverity.HIGH,
                    'suggestion': 'Use batch operations or optimize with joins'
                }
            }
        }
    
    def analyze_file(self, file_change: FileChange) -> List[CodeIssue]:
        """Analyze a file for performance issues.
        
        Args:
            file_change: FileChange object containing file info and content
            
        Returns:
            List of CodeIssue objects found in the file
        """
        if not file_change.content or file_change.status == 'removed':
            return []
        
        issues = []
        extension = self._get_file_extension(file_change.filename)
        
        # Apply general patterns
        issues.extend(self._analyze_patterns(file_change, 'general'))
        
        # Apply language-specific patterns
        if extension == 'py':
            issues.extend(self._analyze_patterns(file_change, 'python'))
        elif extension in ['js', 'ts', 'jsx', 'tsx']:
            issues.extend(self._analyze_patterns(file_change, 'javascript'))
        
        # Additional analysis
        issues.extend(self._analyze_algorithmic_complexity(file_change))
        issues.extend(self._analyze_memory_usage(file_change))
        
        return issues
    
    def _analyze_patterns(self, file_change: FileChange, language: str) -> List[CodeIssue]:
        """Analyze file content using performance patterns.
        
        Args:
            file_change: FileChange object
            language: Language category ('python', 'javascript', 'general')
            
        Returns:
            List of CodeIssue objects
        """
        issues = []
        
        if language not in self.performance_patterns:
            return issues
        
        patterns = self.performance_patterns[language]
        content = file_change.content
        lines = content.split('\n')
        
        for pattern_name, pattern_info in patterns.items():
            # For multiline patterns, search in content
            if re.search(pattern_info['pattern'], content, re.MULTILINE):
                # Find the line number
                for i, line in enumerate(lines, 1):
                    if re.search(pattern_info['pattern'].split('\\s*\\n')[0], line):
                        issue = CodeIssue(
                            type=IssueType.PERFORMANCE,
                            severity=pattern_info['severity'],
                            message=pattern_info['message'],
                            file_path=file_change.filename,
                            line_number=i,
                            rule_id=pattern_name,
                            suggestion=pattern_info.get('suggestion')
                        )
                        issues.append(issue)
                        break
            else:
                # Single line patterns
                for i, line in enumerate(lines, 1):
                    if re.search(pattern_info['pattern'], line):
                        issue = CodeIssue(
                            type=IssueType.PERFORMANCE,
                            severity=pattern_info['severity'],
                            message=pattern_info['message'],
                            file_path=file_change.filename,
                            line_number=i,
                            rule_id=pattern_name,
                            suggestion=pattern_info.get('suggestion')
                        )
                        issues.append(issue)
        
        return issues
    
    def _analyze_algorithmic_complexity(self, file_change: FileChange) -> List[CodeIssue]:
        """Analyze for algorithmic complexity issues.
        
        Args:
            file_change: FileChange object
            
        Returns:
            List of CodeIssue objects
        """
        issues = []
        lines = file_change.content.split('\n')
        
        # Track nested loop depth
        loop_depth = 0
        loop_starts = []
        
        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            
            # Count loop nesting
            if re.match(r'^\s*(for|while)\s+', line):
                loop_depth += 1
                loop_starts.append(i)
                
                if loop_depth >= 3:
                    issues.append(CodeIssue(
                        type=IssueType.PERFORMANCE,
                        severity=IssueSeverity.HIGH,
                        message=f"Triple nested loop detected (O(n³) complexity)",
                        file_path=file_change.filename,
                        line_number=i,
                        rule_id="triple-nested-loop",
                        suggestion="Consider algorithmic optimization or data structure changes"
                    ))
                elif loop_depth == 2:
                    issues.append(CodeIssue(
                        type=IssueType.PERFORMANCE,
                        severity=IssueSeverity.MEDIUM,
                        message="Nested loop detected (O(n²) complexity)",
                        file_path=file_change.filename,
                        line_number=i,
                        rule_id="nested-loop",
                        suggestion="Consider if this can be optimized with better algorithms"
                    ))
            
            # Decrease nesting on dedent (simplified)
            elif loop_depth > 0 and len(line) - len(line.lstrip()) == 0 and stripped:
                loop_depth = 0
                loop_starts = []
        
        return issues
    
    def _analyze_memory_usage(self, file_change: FileChange) -> List[CodeIssue]:
        """Analyze for potential memory usage issues.
        
        Args:
            file_change: FileChange object
            
        Returns:
            List of CodeIssue objects
        """
        issues = []
        lines = file_change.content.split('\n')
        
        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            
            # Large list/dict creation
            if re.search(r'\[.*\].*\*\s*\d{4,}', stripped):
                issues.append(CodeIssue(
                    type=IssueType.PERFORMANCE,
                    severity=IssueSeverity.MEDIUM,
                    message="Large list creation may consume significant memory",
                    file_path=file_change.filename,
                    line_number=i,
                    rule_id="large-list-creation",
                    suggestion="Consider using generators or processing data in chunks"
                ))
            
            # Reading entire file into memory
            if re.search(r'\.read\(\)\s*$', stripped) or re.search(r'\.readlines\(\)\s*$', stripped):
                issues.append(CodeIssue(
                    type=IssueType.PERFORMANCE,
                    severity=IssueSeverity.MEDIUM,
                    message="Reading entire file into memory",
                    file_path=file_change.filename,
                    line_number=i,
                    rule_id="read-entire-file",
                    suggestion="Consider reading file in chunks for large files"
                ))
            
            # Recursive function without memoization
            if re.search(r'def\s+(\w+).*:.*\1\(', stripped):
                issues.append(CodeIssue(
                    type=IssueType.PERFORMANCE,
                    severity=IssueSeverity.LOW,
                    message="Recursive function detected",
                    file_path=file_change.filename,
                    line_number=i,
                    rule_id="recursion-detected",
                    suggestion="Consider memoization or iterative approach for better performance"
                ))
        
        return issues
    
    def get_score(self, issues: List[CodeIssue], lines_of_code: int) -> float:
        """Calculate performance score.
        
        Args:
            issues: List of performance issues found
            lines_of_code: Total lines of code analyzed
            
        Returns:
            Score from 0.0 to 10.0 (higher is better)
        """
        if lines_of_code == 0:
            return 10.0
        
        # Weight performance issues
        penalty = 0
        for issue in issues:
            if issue.severity == IssueSeverity.CRITICAL:
                penalty += 2.5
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
