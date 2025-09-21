#!/usr/bin/env python3
"""
Simple Demo of PR Review Agent
This version works without external dependencies for demonstration.
"""

import json
import os
import re
from datetime import datetime
from typing import List, Dict, Any, Optional


class SimpleCodeIssue:
    """Simple code issue representation."""
    def __init__(self, type_name: str, severity: str, message: str, file_path: str, line_number: int = 0):
        self.type = type_name
        self.severity = severity
        self.message = message
        self.file_path = file_path
        self.line_number = line_number


class SimplePRAnalyzer:
    """Simplified PR analyzer for demonstration."""
    
    def __init__(self):
        self.security_patterns = {
            'hardcoded_password': r'(?i)(password|pwd|pass)\s*=\s*["\'][^"\']{3,}["\']',
            'sql_injection': r'(?i)(execute|query)\s*\(\s*["\'].*%s.*["\']',
            'debug_mode': r'(?i)debug\s*=\s*true',
        }
        
        self.quality_patterns = {
            'long_line': r'.{120,}',
            'todo_comment': r'(?i)(TODO|FIXME|HACK)',
            'print_statement': r'print\s*\(',
        }
    
    def analyze_code(self, code: str, filename: str) -> List[SimpleCodeIssue]:
        """Analyze code and return issues found."""
        issues = []
        lines = code.split('\n')
        
        for i, line in enumerate(lines, 1):
            # Security checks
            for pattern_name, pattern in self.security_patterns.items():
                if re.search(pattern, line):
                    issues.append(SimpleCodeIssue(
                        'security', 'high', 
                        f'Security issue: {pattern_name}', 
                        filename, i
                    ))
            
            # Quality checks
            for pattern_name, pattern in self.quality_patterns.items():
                if re.search(pattern, line):
                    severity = 'medium' if pattern_name == 'long_line' else 'low'
                    issues.append(SimpleCodeIssue(
                        'quality', severity, 
                        f'Quality issue: {pattern_name}', 
                        filename, i
                    ))
        
        return issues
    
    def calculate_score(self, issues: List[SimpleCodeIssue], lines_of_code: int) -> float:
        """Calculate a quality score based on issues."""
        if lines_of_code == 0:
            return 10.0
        
        penalty = 0
        for issue in issues:
            if issue.severity == 'high':
                penalty += 2.0
            elif issue.severity == 'medium':
                penalty += 1.0
            else:
                penalty += 0.5
        
        # Normalize by lines of code
        normalized_penalty = penalty / max(lines_of_code / 50, 1)
        score = max(0.0, 10.0 - normalized_penalty)
        return round(score, 2)
    
    def generate_report(self, issues: List[SimpleCodeIssue], score: float, filename: str) -> str:
        """Generate a simple analysis report."""
        report = []
        report.append("# 🔍 PR Review Agent - Analysis Report")
        report.append("")
        report.append(f"**File Analyzed:** {filename}")
        report.append(f"**Overall Score:** {score}/10")
        report.append(f"**Issues Found:** {len(issues)}")
        report.append("")
        
        if issues:
            # Group by severity
            high_issues = [i for i in issues if i.severity == 'high']
            medium_issues = [i for i in issues if i.severity == 'medium']
            low_issues = [i for i in issues if i.severity == 'low']
            
            report.append("## 🚨 Issues Summary")
            report.append("")
            report.append(f"- 🔴 High: {len(high_issues)}")
            report.append(f"- 🟡 Medium: {len(medium_issues)}")
            report.append(f"- 🟢 Low: {len(low_issues)}")
            report.append("")
            
            if high_issues:
                report.append("### 🔴 High Severity Issues")
                for issue in high_issues:
                    report.append(f"- **Line {issue.line_number}**: {issue.message}")
                report.append("")
            
            if medium_issues:
                report.append("### 🟡 Medium Severity Issues")
                for issue in medium_issues:
                    report.append(f"- **Line {issue.line_number}**: {issue.message}")
                report.append("")
            
            if low_issues:
                report.append("### 🟢 Low Severity Issues")
                for issue in low_issues[:5]:  # Show first 5
                    report.append(f"- **Line {issue.line_number}**: {issue.message}")
                if len(low_issues) > 5:
                    report.append(f"- ... and {len(low_issues) - 5} more")
                report.append("")
        else:
            report.append("✅ **No issues found! Great job!**")
            report.append("")
        
        # Recommendations
        report.append("## 💡 Recommendations")
        report.append("")
        if score >= 9.0:
            report.append("✅ Excellent code quality - ready for merge!")
        elif score >= 7.0:
            report.append("🟡 Good code quality - consider addressing high/medium issues")
        elif score >= 5.0:
            report.append("🟠 Code needs improvement - please fix issues before merging")
        else:
            report.append("🔴 Significant issues found - major improvements needed")
        
        report.append("")
        report.append(f"*Report generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}*")
        
        return "\n".join(report)


def demo_file_analysis():
    """Demo analyzing a Python file."""
    print("🔍 PR Review Agent - Simple Demo")
    print("=" * 40)
    
    # Sample code to analyze (you can replace this with actual file content)
    sample_code = '''
import os
import sys

# TODO: Fix this function
def process_data(data):
    password = "hardcoded_secret_123"  # Security issue
    debug = True  # Debug mode enabled
    
    if len(data) > 0:
        query = "SELECT * FROM users WHERE id = %s" % data  # SQL injection risk
        print("Processing:", query)  # Print statement
        
        # This line is way too long and exceeds the recommended 120 character limit for better readability and maintainability
        result = some_very_long_function_name_that_makes_this_line_extremely_long_and_hard_to_read()
        
        return result
    return None

def main():
    data = input("Enter data: ")
    result = process_data(data)
    print("Result:", result)

if __name__ == "__main__":
    main()
'''
    
    # Analyze the code
    analyzer = SimplePRAnalyzer()
    issues = analyzer.analyze_code(sample_code, "sample.py")
    
    # Calculate score
    lines_of_code = len([line for line in sample_code.split('\n') if line.strip()])
    score = analyzer.calculate_score(issues, lines_of_code)
    
    # Generate and display report
    report = analyzer.generate_report(issues, score, "sample.py")
    print(report)
    
    # Save report to file
    with open("analysis_report.md", "w") as f:
        f.write(report)
    
    print(f"\n📄 Report saved to: analysis_report.md")
    print(f"📊 Final Score: {score}/10")
    
    return score >= 7.0  # Return True if code quality is acceptable


def demo_custom_file():
    """Demo analyzing a custom file."""
    filename = input("\nEnter Python file path to analyze (or press Enter for demo): ").strip()
    
    if not filename:
        print("Using demo code...")
        return demo_file_analysis()
    
    if not os.path.exists(filename):
        print(f"❌ File not found: {filename}")
        return False
    
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            code = f.read()
        
        print(f"\n🔍 Analyzing: {filename}")
        print("=" * 40)
        
        analyzer = SimplePRAnalyzer()
        issues = analyzer.analyze_code(code, filename)
        
        lines_of_code = len([line for line in code.split('\n') if line.strip()])
        score = analyzer.calculate_score(issues, lines_of_code)
        
        report = analyzer.generate_report(issues, score, filename)
        print(report)
        
        # Save report
        report_filename = f"analysis_{os.path.basename(filename)}.md"
        with open(report_filename, "w") as f:
            f.write(report)
        
        print(f"\n📄 Report saved to: {report_filename}")
        print(f"📊 Final Score: {score}/10")
        
        return score >= 7.0
        
    except Exception as e:
        print(f"❌ Error analyzing file: {e}")
        return False


if __name__ == "__main__":
    print("🚀 Welcome to PR Review Agent Demo!")
    print("\nChoose an option:")
    print("1. Demo with sample code")
    print("2. Analyze your own Python file")
    
    choice = input("\nEnter choice (1 or 2): ").strip()
    
    if choice == "2":
        success = demo_custom_file()
    else:
        success = demo_file_analysis()
    
    if success:
        print("\n✅ Analysis complete - Code quality is acceptable!")
    else:
        print("\n⚠️  Analysis complete - Code needs improvement!")
