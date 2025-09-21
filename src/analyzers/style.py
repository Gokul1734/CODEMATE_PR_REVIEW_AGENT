"""Style analyzer for code formatting and conventions."""
import re
from typing import List, Dict, Any
from ..models import CodeIssue, FileChange, IssueType, IssueSeverity
from .base import BaseAnalyzer


class StyleAnalyzer(BaseAnalyzer):
    """Analyzer for code style and formatting."""
    
    def __init__(self, config: Dict[str, Any] = None):
        """Initialize the style analyzer."""
        super().__init__(config)
        
        # Style rules
        self.style_rules = {
            'trailing_whitespace': {
                'pattern': r'[ \t]+$',
                'message': 'Trailing whitespace',
                'severity': IssueSeverity.LOW
            },
            'mixed_tabs_spaces': {
                'pattern': r'^(\t+ +| +\t+)',
                'message': 'Mixed tabs and spaces for indentation',
                'severity': IssueSeverity.MEDIUM
            },
            'long_line': {
                'threshold': 120,
                'message': 'Line too long',
                'severity': IssueSeverity.LOW
            },
            'multiple_blank_lines': {
                'threshold': 2,
                'message': 'Too many consecutive blank lines',
                'severity': IssueSeverity.LOW
            }
        }
        
        # Language-specific rules
        self.python_rules = {
            'missing_docstring': {
                'pattern': r'^(class|def)\s+\w+.*:$',
                'message': 'Missing docstring',
                'severity': IssueSeverity.LOW
            },
            'import_order': {
                'message': 'Imports not properly organized',
                'severity': IssueSeverity.LOW
            },
            'naming_convention': {
                'class_pattern': r'^[A-Z][a-zA-Z0-9]*$',
                'function_pattern': r'^[a-z_][a-z0-9_]*$',
                'constant_pattern': r'^[A-Z_][A-Z0-9_]*$',
                'severity': IssueSeverity.LOW
            }
        }
    
    def analyze_file(self, file_change: FileChange) -> List[CodeIssue]:
        """Analyze a file for style issues.
        
        Args:
            file_change: FileChange object containing file info and content
            
        Returns:
            List of CodeIssue objects found in the file
        """
        if not file_change.content or file_change.status == 'removed':
            return []
        
        issues = []
        
        # General style analysis
        issues.extend(self._analyze_general_style(file_change))
        
        # Language-specific analysis
        extension = self._get_file_extension(file_change.filename)
        if extension == 'py':
            issues.extend(self._analyze_python_style(file_change))
        elif extension in ['js', 'ts', 'jsx', 'tsx']:
            issues.extend(self._analyze_javascript_style(file_change))
        
        return issues
    
    def _analyze_general_style(self, file_change: FileChange) -> List[CodeIssue]:
        """Analyze general style issues applicable to all languages.
        
        Args:
            file_change: FileChange object
            
        Returns:
            List of CodeIssue objects
        """
        issues = []
        lines = file_change.content.split('\n')
        
        blank_line_count = 0
        
        for i, line in enumerate(lines, 1):
            # Check trailing whitespace
            if re.search(self.style_rules['trailing_whitespace']['pattern'], line):
                issues.append(CodeIssue(
                    type=IssueType.STYLE,
                    severity=self.style_rules['trailing_whitespace']['severity'],
                    message=self.style_rules['trailing_whitespace']['message'],
                    file_path=file_change.filename,
                    line_number=i,
                    rule_id="trailing-whitespace"
                ))
            
            # Check mixed tabs and spaces
            if re.search(self.style_rules['mixed_tabs_spaces']['pattern'], line):
                issues.append(CodeIssue(
                    type=IssueType.STYLE,
                    severity=self.style_rules['mixed_tabs_spaces']['severity'],
                    message=self.style_rules['mixed_tabs_spaces']['message'],
                    file_path=file_change.filename,
                    line_number=i,
                    rule_id="mixed-indentation"
                ))
            
            # Check line length
            if len(line.rstrip()) > self.style_rules['long_line']['threshold']:
                issues.append(CodeIssue(
                    type=IssueType.STYLE,
                    severity=self.style_rules['long_line']['severity'],
                    message=f"{self.style_rules['long_line']['message']} ({len(line.rstrip())} > {self.style_rules['long_line']['threshold']})",
                    file_path=file_change.filename,
                    line_number=i,
                    rule_id="line-too-long"
                ))
            
            # Check for multiple blank lines
            if not line.strip():
                blank_line_count += 1
            else:
                if blank_line_count > self.style_rules['multiple_blank_lines']['threshold']:
                    issues.append(CodeIssue(
                        type=IssueType.STYLE,
                        severity=self.style_rules['multiple_blank_lines']['severity'],
                        message=f"{self.style_rules['multiple_blank_lines']['message']} ({blank_line_count})",
                        file_path=file_change.filename,
                        line_number=i - blank_line_count,
                        rule_id="multiple-blank-lines"
                    ))
                blank_line_count = 0
        
        return issues
    
    def _analyze_python_style(self, file_change: FileChange) -> List[CodeIssue]:
        """Analyze Python-specific style issues.
        
        Args:
            file_change: FileChange object
            
        Returns:
            List of CodeIssue objects
        """
        issues = []
        lines = file_change.content.split('\n')
        
        import_section = True
        has_imports = False
        standard_imports = []
        third_party_imports = []
        local_imports = []
        
        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            
            # Check for missing docstrings
            if re.match(self.python_rules['missing_docstring']['pattern'], stripped):
                # Look ahead for docstring
                next_line_idx = i
                found_docstring = False
                
                while next_line_idx < len(lines):
                    next_line = lines[next_line_idx].strip()
                    if next_line.startswith('"""') or next_line.startswith("'''"):
                        found_docstring = True
                        break
                    elif next_line and not next_line.startswith('#'):
                        break
                    next_line_idx += 1
                
                if not found_docstring:
                    issues.append(CodeIssue(
                        type=IssueType.STYLE,
                        severity=self.python_rules['missing_docstring']['severity'],
                        message=self.python_rules['missing_docstring']['message'],
                        file_path=file_change.filename,
                        line_number=i,
                        rule_id="missing-docstring"
                    ))
            
            # Check naming conventions
            class_match = re.match(r'^class\s+(\w+)', stripped)
            if class_match:
                class_name = class_match.group(1)
                if not re.match(self.python_rules['naming_convention']['class_pattern'], class_name):
                    issues.append(CodeIssue(
                        type=IssueType.STYLE,
                        severity=self.python_rules['naming_convention']['severity'],
                        message=f"Class name '{class_name}' should use CamelCase",
                        file_path=file_change.filename,
                        line_number=i,
                        rule_id="class-naming"
                    ))
            
            function_match = re.match(r'^def\s+(\w+)', stripped)
            if function_match:
                function_name = function_match.group(1)
                if not re.match(self.python_rules['naming_convention']['function_pattern'], function_name):
                    issues.append(CodeIssue(
                        type=IssueType.STYLE,
                        severity=self.python_rules['naming_convention']['severity'],
                        message=f"Function name '{function_name}' should use snake_case",
                        file_path=file_change.filename,
                        line_number=i,
                        rule_id="function-naming"
                    ))
            
            # Track imports for ordering check
            if import_section:
                if stripped.startswith('import ') or stripped.startswith('from '):
                    has_imports = True
                    if self._is_standard_library_import(stripped):
                        standard_imports.append((i, stripped))
                    elif self._is_third_party_import(stripped):
                        third_party_imports.append((i, stripped))
                    else:
                        local_imports.append((i, stripped))
                elif stripped and not stripped.startswith('#'):
                    import_section = False
        
        # Check import ordering
        if has_imports:
            issues.extend(self._check_import_order(
                file_change.filename, 
                standard_imports, 
                third_party_imports, 
                local_imports
            ))
        
        return issues
    
    def _analyze_javascript_style(self, file_change: FileChange) -> List[CodeIssue]:
        """Analyze JavaScript/TypeScript-specific style issues.
        
        Args:
            file_change: FileChange object
            
        Returns:
            List of CodeIssue objects
        """
        issues = []
        lines = file_change.content.split('\n')
        
        for i, line in enumerate(lines, 1):
            stripped = line.strip()
            
            # Check for var usage (should use let/const)
            if re.match(r'^var\s+\w+', stripped):
                issues.append(CodeIssue(
                    type=IssueType.STYLE,
                    severity=IssueSeverity.LOW,
                    message="Use 'let' or 'const' instead of 'var'",
                    file_path=file_change.filename,
                    line_number=i,
                    rule_id="no-var"
                ))
            
            # Check for missing semicolons
            if (stripped.endswith('}') or 
                re.match(r'.*[^;{}]\s*$', stripped) and 
                not stripped.startswith('//') and
                not stripped.endswith(',') and
                not stripped.endswith('{') and
                stripped):
                
                issues.append(CodeIssue(
                    type=IssueType.STYLE,
                    severity=IssueSeverity.LOW,
                    message="Missing semicolon",
                    file_path=file_change.filename,
                    line_number=i,
                    rule_id="missing-semicolon"
                ))
        
        return issues
    
    def _is_standard_library_import(self, import_line: str) -> bool:
        """Check if import is from standard library.
        
        Args:
            import_line: Import statement
            
        Returns:
            True if standard library import
        """
        standard_modules = {
            'os', 'sys', 'json', 're', 'datetime', 'time', 'math', 'random',
            'collections', 'itertools', 'functools', 'typing', 'pathlib',
            'subprocess', 'threading', 'multiprocessing', 'urllib', 'http'
        }
        
        for module in standard_modules:
            if f'import {module}' in import_line or f'from {module}' in import_line:
                return True
        return False
    
    def _is_third_party_import(self, import_line: str) -> bool:
        """Check if import is from third-party library.
        
        Args:
            import_line: Import statement
            
        Returns:
            True if third-party import
        """
        # Simple heuristic - if it's not standard library and doesn't start with '.'
        return not self._is_standard_library_import(import_line) and not '.import' in import_line
    
    def _check_import_order(self, filename: str, standard: List, third_party: List, local: List) -> List[CodeIssue]:
        """Check if imports are properly ordered.
        
        Args:
            filename: Name of the file
            standard: Standard library imports
            third_party: Third-party imports
            local: Local imports
            
        Returns:
            List of CodeIssue objects
        """
        issues = []
        
        # Check if imports are in the right order
        all_imports = standard + third_party + local
        if len(all_imports) > 1:
            # Simple check - if we have mixed types not in order
            types = []
            for line_num, import_line in all_imports:
                if (line_num, import_line) in standard:
                    types.append('standard')
                elif (line_num, import_line) in third_party:
                    types.append('third_party')
                else:
                    types.append('local')
            
            expected_order = ['standard'] * len(standard) + ['third_party'] * len(third_party) + ['local'] * len(local)
            
            if types != expected_order:
                issues.append(CodeIssue(
                    type=IssueType.STYLE,
                    severity=IssueSeverity.LOW,
                    message="Imports should be ordered: standard library, third-party, local",
                    file_path=filename,
                    line_number=all_imports[0][0],
                    rule_id="import-order"
                ))
        
        return issues
    
    def get_score(self, issues: List[CodeIssue], lines_of_code: int) -> float:
        """Calculate style score.
        
        Args:
            issues: List of style issues found
            lines_of_code: Total lines of code analyzed
            
        Returns:
            Score from 0.0 to 10.0 (higher is better)
        """
        if lines_of_code == 0:
            return 10.0
        
        # Style issues are generally less critical
        penalty = 0
        for issue in issues:
            if issue.severity == IssueSeverity.CRITICAL:
                penalty += 1.0
            elif issue.severity == IssueSeverity.HIGH:
                penalty += 0.7
            elif issue.severity == IssueSeverity.MEDIUM:
                penalty += 0.5
            elif issue.severity == IssueSeverity.LOW:
                penalty += 0.3
            else:  # INFO
                penalty += 0.1
        
        # Normalize by lines of code
        normalized_penalty = penalty / max(lines_of_code / 100, 1)
        
        # Calculate score (10 is perfect, 0 is worst)
        score = max(0.0, 10.0 - normalized_penalty)
        return round(score, 2)
