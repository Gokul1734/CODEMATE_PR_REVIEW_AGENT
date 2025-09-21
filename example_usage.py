#!/usr/bin/env python3
"""
Example usage of PR Review Agent programmatically.
This demonstrates how to use the PR Review Agent as a Python library.
"""

import os
import sys
from pathlib import Path

# Add src directory to Python path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from src.config_loader import ConfigLoader
from src.pr_analyzer import PRAnalyzer


def main():
    """Example of using PR Review Agent programmatically."""
    
    # Set up environment variables (you can also use a .env file)
    os.environ['GITHUB_TOKEN'] = 'your_github_token_here'
    # os.environ['OPENAI_API_KEY'] = 'your_openai_key_here'  # Optional for AI suggestions
    
    # Load configuration
    config_loader = ConfigLoader('config.yaml')
    config = config_loader.load_config()
    
    # Validate configuration
    errors = config_loader.validate_config(config)
    if errors:
        print("Configuration errors:")
        for error in errors:
            print(f"  - {error}")
        return
    
    # Initialize analyzer
    analyzer = PRAnalyzer(config.dict())
    
    # Example: Analyze a GitHub PR
    print("Analyzing GitHub PR...")
    
    # Replace with actual values
    server_type = 'github'
    repo_owner = 'owner'
    repo_name = 'repository'
    pr_number = 123
    
    # Perform analysis
    review = analyzer.analyze_pr(server_type, repo_owner, repo_name, pr_number)
    
    if review:
        print(f"\n✅ Analysis Complete!")
        print(f"Overall Score: {review.metrics.overall_score}/10")
        print(f"Issues Found: {len(review.issues)}")
        print(f"Files Analyzed: {len(review.pr.files_changed)}")
        
        # Generate different report formats
        print("\n📄 Generating Reports...")
        
        # Markdown report
        markdown_report = analyzer.generate_report(review, 'markdown')
        with open('pr_analysis_report.md', 'w') as f:
            f.write(markdown_report)
        print("  - Markdown report saved to pr_analysis_report.md")
        
        # JSON report
        json_report = analyzer.generate_report(review, 'json')
        with open('pr_analysis_report.json', 'w') as f:
            f.write(json_report)
        print("  - JSON report saved to pr_analysis_report.json")
        
        # HTML report
        html_report = analyzer.generate_report(review, 'html')
        with open('pr_analysis_report.html', 'w') as f:
            f.write(html_report)
        print("  - HTML report saved to pr_analysis_report.html")
        
        # Display summary
        print(f"\n📊 Score Breakdown:")
        print(f"  Security:       {review.metrics.security_score}/10")
        print(f"  Complexity:     {review.metrics.complexity_score}/10")
        print(f"  Maintainability: {review.metrics.maintainability_score}/10")
        print(f"  Style:          {review.metrics.style_score}/10")
        print(f"  Performance:    {review.metrics.performance_score}/10")
        
        # Show top issues
        if review.issues:
            print(f"\n🚨 Top Issues:")
            for i, issue in enumerate(review.issues[:5], 1):
                print(f"  {i}. [{issue.severity.value.upper()}] {issue.message}")
                print(f"     File: {issue.file_path}:{issue.line_number}")
        
        # Show recommendations
        if review.recommendations:
            print(f"\n💡 Recommendations:")
            for i, rec in enumerate(review.recommendations, 1):
                print(f"  {i}. {rec}")
        
        # Show AI suggestions if available
        if review.ai_suggestions:
            print(f"\n🤖 AI Suggestions:")
            for i, suggestion in enumerate(review.ai_suggestions, 1):
                print(f"  {i}. {suggestion}")
        
        # Optional: Post comments to PR
        # post_success = analyzer.post_review_comments(server_type, repo_owner, repo_name, pr_number, review)
        # if post_success:
        #     print("\n✅ Review comments posted to PR")
        
    else:
        print("❌ Failed to analyze PR")


if __name__ == '__main__':
    main()
