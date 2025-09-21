#!/usr/bin/env python3
"""
Quick Demo of PR Review Agent - No External Dependencies Required
This demonstrates the core functionality without needing to install packages.
"""

import re
import os
from datetime import datetime

def analyze_sample_code():
    """Analyze sample code to demonstrate functionality."""
    
    print("🔍 PR Review Agent - Quick Demo")
    print("=" * 50)
    
    # Sample problematic code
    sample_code = '''
import os
import sys

def login_user(username, password_input):
    # Security issues below
    admin_password = "admin123"  # Hardcoded password
    debug_mode = True
    
    # SQL injection vulnerability
    query = f"SELECT * FROM users WHERE username = '{username}'"
    
    # Performance issue - inefficient loop
    for i in range(1000):
        for j in range(1000):
            print(f"Processing {i}, {j}")  # Print in production
    
    # Style issues
    very_long_line_that_exceeds_the_recommended_length_limit_and_makes_code_hard_to_read_and_maintain = True
    
    return True

# TODO: Fix security issues
def process_data(data):
    if data == None:  # Style: should use 'is None'
        return
    
    # More issues...
    eval(data)  # Security: dangerous eval
'''
    
    print("📝 Analyzing Sample Code...")
    print("-" * 30)
    
    # Simple analysis
    issues = []
    lines = sample_code.split('\n')
    
    security_patterns = {
        'hardcoded_password': r'(password|pwd)\s*=\s*["\'][^"\']+["\']',
        'sql_injection': r'f".*SELECT.*{.*}"',
        'dangerous_eval': r'eval\s*\(',
    }
    
    quality_patterns = {
        'print_statement': r'print\s*\(',
        'todo_comment': r'TODO',
        'long_line': r'.{80,}',
        'none_comparison': r'==\s*None',
    }
    
    # Analyze each line
    for i, line in enumerate(lines, 1):
        line_stripped = line.strip()
        if not line_stripped:
            continue
            
        # Check security issues
        for pattern_name, pattern in security_patterns.items():
            if re.search(pattern, line, re.IGNORECASE):
                issues.append({
                    'line': i,
                    'type': 'Security',
                    'severity': 'HIGH',
                    'message': f'{pattern_name.replace("_", " ").title()} detected',
                    'code': line_stripped
                })
        
        # Check quality issues
        for pattern_name, pattern in quality_patterns.items():
            if re.search(pattern, line, re.IGNORECASE):
                severity = 'HIGH' if pattern_name == 'dangerous_eval' else 'MEDIUM'
                issues.append({
                    'line': i,
                    'type': 'Quality',
                    'severity': severity,
                    'message': f'{pattern_name.replace("_", " ").title()} found',
                    'code': line_stripped
                })
    
    # Calculate score
    total_lines = len([l for l in lines if l.strip()])
    penalty = sum(2 if i['severity'] == 'HIGH' else 1 for i in issues)
    score = max(0, 10 - (penalty / max(total_lines / 10, 1)))
    
    # Display results
    print(f"📊 ANALYSIS RESULTS")
    print(f"Lines of Code: {total_lines}")
    print(f"Issues Found: {len(issues)}")
    print(f"Overall Score: {score:.1f}/10")
    
    # Group issues by severity
    high_issues = [i for i in issues if i['severity'] == 'HIGH']
    medium_issues = [i for i in issues if i['severity'] == 'MEDIUM']
    
    print(f"\n🚨 ISSUE BREAKDOWN:")
    print(f"🔴 High Severity: {len(high_issues)}")
    print(f"🟡 Medium Severity: {len(medium_issues)}")
    
    if high_issues:
        print(f"\n🔴 HIGH SEVERITY ISSUES:")
        for issue in high_issues:
            print(f"  Line {issue['line']}: {issue['message']}")
            print(f"    Code: {issue['code']}")
    
    if medium_issues:
        print(f"\n🟡 MEDIUM SEVERITY ISSUES:")
        for issue in medium_issues[:3]:  # Show first 3
            print(f"  Line {issue['line']}: {issue['message']}")
        if len(medium_issues) > 3:
            print(f"  ... and {len(medium_issues) - 3} more")
    
    # Recommendations
    print(f"\n💡 RECOMMENDATIONS:")
    if score >= 8:
        print("✅ Good code quality - minor improvements suggested")
    elif score >= 6:
        print("🟡 Acceptable quality - address high severity issues")
    else:
        print("🔴 Poor quality - significant improvements needed")
    
    print(f"\n📄 Analysis complete!")
    return score, issues

def analyze_custom_file(filepath):
    """Analyze a custom Python file."""
    if not os.path.exists(filepath):
        print(f"❌ File not found: {filepath}")
        return
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        print(f"🔍 Analyzing: {filepath}")
        print("=" * 50)
        
        # Simple analysis (you can expand this)
        lines = content.split('\n')
        issues = 0
        
        for i, line in enumerate(lines, 1):
            if 'password' in line.lower() and '=' in line:
                issues += 1
                print(f"⚠️  Line {i}: Possible hardcoded password")
            
            if 'print(' in line and not line.strip().startswith('#'):
                issues += 1
                print(f"ℹ️  Line {i}: Print statement (consider logging)")
            
            if len(line) > 100:
                issues += 1
                print(f"📏 Line {i}: Long line ({len(line)} chars)")
        
        total_lines = len([l for l in lines if l.strip()])
        score = max(0, 10 - (issues / max(total_lines / 20, 1)))
        
        print(f"\n📊 Results for {os.path.basename(filepath)}:")
        print(f"Lines of Code: {total_lines}")
        print(f"Issues Found: {issues}")
        print(f"Score: {score:.1f}/10")
        
    except Exception as e:
        print(f"❌ Error reading file: {e}")

if __name__ == "__main__":
    print("🚀 PR Review Agent - Quick Demo")
    print("Choose an option:")
    print("1. Run demo with sample code")
    print("2. Analyze a Python file")
    print("3. Show project structure")
    
    try:
        choice = input("\nEnter choice (1-3): ").strip()
        
        if choice == "1":
            analyze_sample_code()
        elif choice == "2":
            filepath = input("Enter Python file path: ").strip()
            analyze_custom_file(filepath)
        elif choice == "3":
            print("\n📁 Project Structure:")
            print("""
CODEMATE_PR_REVIEW_AGENT/
├── src/                     # Main source code
│   ├── models.py           # Data models
│   ├── pr_analyzer.py      # Main analyzer
│   ├── cli.py              # Command line interface
│   ├── git_providers/      # GitHub, GitLab, Bitbucket
│   └── analyzers/          # Code analysis modules
├── main.py                 # Entry point
├── config.yaml             # Configuration
├── requirements.txt        # Dependencies
├── simple_demo.py          # Simple demo
└── run_demo.py            # This file
            """)
        else:
            print("Running default demo...")
            analyze_sample_code()
            
    except KeyboardInterrupt:
        print("\n\n👋 Demo interrupted. Goodbye!")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("Running default demo...")
        analyze_sample_code()
