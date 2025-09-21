"""Report generator for PR analysis results."""
import json
from datetime import datetime
from typing import Dict, Any
from .models import PRReview, IssueSeverity, IssueType


class ReportGenerator:
    """Generator for PR analysis reports in various formats."""
    
    def __init__(self, config: Dict[str, Any]):
        """Initialize the report generator.
        
        Args:
            config: Output configuration dictionary
        """
        self.config = config
        self.include_scores = config.get('include_scores', True)
        self.include_suggestions = config.get('include_suggestions', True)
        self.include_details = config.get('include_details', True)
    
    def generate_report(self, review: PRReview, format_type: str = "markdown") -> str:
        """Generate a formatted report of the PR analysis.
        
        Args:
            review: PRReview object with analysis results
            format_type: Output format (markdown, html, json, text)
            
        Returns:
            Formatted report string
        """
        if format_type.lower() == 'markdown':
            return self._generate_markdown_report(review)
        elif format_type.lower() == 'html':
            return self._generate_html_report(review)
        elif format_type.lower() == 'json':
            return self._generate_json_report(review)
        elif format_type.lower() == 'text':
            return self._generate_text_report(review)
        else:
            raise ValueError(f"Unsupported format: {format_type}")
    
    def _generate_markdown_report(self, review: PRReview) -> str:
        """Generate Markdown format report.
        
        Args:
            review: PRReview object
            
        Returns:
            Markdown formatted report
        """
        report = []
        
        # Header
        report.append("# 🔍 Pull Request Analysis Report")
        report.append("")
        
        # PR Information
        report.append("## 📋 Pull Request Information")
        report.append("")
        report.append(f"- **Title:** {review.pr.title}")
        report.append(f"- **Author:** {review.pr.author}")
        report.append(f"- **Server:** {review.pr.server_type.value.title()}")
        report.append(f"- **Branch:** `{review.pr.source_branch}` → `{review.pr.target_branch}`")
        report.append(f"- **Files Changed:** {len(review.pr.files_changed)}")
        report.append(f"- **Lines of Code:** {review.metrics.lines_of_code}")
        report.append(f"- **Analysis Duration:** {review.review_duration:.2f}s")
        report.append("")
        
        # Overall Score
        if self.include_scores:
            report.append("## 📊 Overall Score")
            report.append("")
            
            score = review.metrics.overall_score
            grade = self._get_grade(score)
            quality_level = self._get_quality_level(score)
            
            # Score visualization
            score_bar = self._create_score_bar(score)
            report.append(f"### {score}/10 ({grade}) - {quality_level}")
            report.append("")
            report.append(f"```")
            report.append(f"{score_bar}")
            report.append(f"```")
            report.append("")
            
            # Individual scores
            report.append("### 📈 Score Breakdown")
            report.append("")
            report.append("| Category | Score | Weight |")
            report.append("|----------|-------|--------|")
            report.append(f"| 🔒 Security | {review.metrics.security_score}/10 | 30% |")
            report.append(f"| 🔧 Complexity | {review.metrics.complexity_score}/10 | 25% |")
            report.append(f"| 📝 Maintainability | {review.metrics.maintainability_score}/10 | 25% |")
            report.append(f"| 🎨 Style | {review.metrics.style_score}/10 | 10% |")
            report.append(f"| ⚡ Performance | {review.metrics.performance_score}/10 | 10% |")
            report.append("")
        
        # Issue Summary
        report.append("## 🚨 Issue Summary")
        report.append("")
        
        issue_counts = self._count_issues_by_severity(review.issues)
        total_issues = sum(issue_counts.values())
        
        if total_issues == 0:
            report.append("✅ **No issues found!** Great job!")
        else:
            report.append("| Severity | Count | Description |")
            report.append("|----------|-------|-------------|")
            
            severity_icons = {
                IssueSeverity.CRITICAL: "🔴",
                IssueSeverity.HIGH: "🟠", 
                IssueSeverity.MEDIUM: "🟡",
                IssueSeverity.LOW: "🟢",
                IssueSeverity.INFO: "🔵"
            }
            
            for severity in [IssueSeverity.CRITICAL, IssueSeverity.HIGH, IssueSeverity.MEDIUM, IssueSeverity.LOW, IssueSeverity.INFO]:
                count = issue_counts.get(severity, 0)
                if count > 0:
                    icon = severity_icons[severity]
                    desc = self._get_severity_description(severity)
                    report.append(f"| {icon} {severity.value.title()} | {count} | {desc} |")
        
        report.append("")
        
        # Detailed Issues
        if self.include_details and review.issues:
            report.append("## 🔍 Detailed Issues")
            report.append("")
            
            # Group issues by type
            issues_by_type = {}
            for issue in review.issues:
                if issue.type not in issues_by_type:
                    issues_by_type[issue.type] = []
                issues_by_type[issue.type].append(issue)
            
            type_icons = {
                IssueType.SECURITY: "🔒",
                IssueType.BUG: "🐛",
                IssueType.PERFORMANCE: "⚡",
                IssueType.COMPLEXITY: "🔧",
                IssueType.STYLE: "🎨",
                IssueType.MAINTAINABILITY: "📝",
                IssueType.BEST_PRACTICE: "💡"
            }
            
            for issue_type, issues in issues_by_type.items():
                icon = type_icons.get(issue_type, "❓")
                report.append(f"### {icon} {issue_type.value.replace('_', ' ').title()} Issues")
                report.append("")
                
                for issue in issues[:10]:  # Limit to first 10 per type
                    severity_icon = severity_icons.get(issue.severity, "❓")
                    report.append(f"**{severity_icon} {issue.file_path}:{issue.line_number}**")
                    report.append(f"- {issue.message}")
                    if issue.suggestion:
                        report.append(f"- *Suggestion: {issue.suggestion}*")
                    report.append("")
                
                if len(issues) > 10:
                    report.append(f"*... and {len(issues) - 10} more issues*")
                    report.append("")
        
        # AI Suggestions
        if self.include_suggestions and review.ai_suggestions:
            report.append("## 🤖 AI-Powered Suggestions")
            report.append("")
            
            for i, suggestion in enumerate(review.ai_suggestions, 1):
                report.append(f"{i}. {suggestion}")
                report.append("")
        
        # Recommendations
        if review.recommendations:
            report.append("## 💡 Recommendations")
            report.append("")
            
            for recommendation in review.recommendations:
                report.append(f"- {recommendation}")
            
            report.append("")
        
        # Footer
        report.append("---")
        report.append(f"*Report generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} by PR Review Agent*")
        
        return "\n".join(report)
    
    def _generate_html_report(self, review: PRReview) -> str:
        """Generate HTML format report.
        
        Args:
            review: PRReview object
            
        Returns:
            HTML formatted report
        """
        # Convert markdown to HTML (basic conversion)
        markdown_report = self._generate_markdown_report(review)
        
        # Basic markdown to HTML conversion
        html_report = markdown_report.replace('\n', '<br>\n')
        html_report = html_report.replace('# ', '<h1>').replace('<br>\n<h1>', '</h1>\n<h1>')
        html_report = html_report.replace('## ', '<h2>').replace('<br>\n<h2>', '</h2>\n<h2>')
        html_report = html_report.replace('### ', '<h3>').replace('<br>\n<h3>', '</h3>\n<h3>')
        html_report = html_report.replace('**', '<strong>').replace('</strong>', '</strong>')
        html_report = html_report.replace('*', '<em>').replace('</em>', '</em>')
        
        # Wrap in HTML structure
        html = f"""
<!DOCTYPE html>
<html>
<head>
    <title>PR Analysis Report</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; }}
        h1, h2, h3 {{ color: #333; }}
        table {{ border-collapse: collapse; width: 100%; }}
        th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
        th {{ background-color: #f2f2f2; }}
        .score-bar {{ font-family: monospace; background: #f5f5f5; padding: 10px; }}
    </style>
</head>
<body>
{html_report}
</body>
</html>
"""
        return html
    
    def _generate_json_report(self, review: PRReview) -> str:
        """Generate JSON format report.
        
        Args:
            review: PRReview object
            
        Returns:
            JSON formatted report
        """
        # Convert PRReview to dictionary
        report_data = {
            'pr_info': {
                'title': review.pr.title,
                'author': review.pr.author,
                'server_type': review.pr.server_type.value,
                'source_branch': review.pr.source_branch,
                'target_branch': review.pr.target_branch,
                'files_changed': len(review.pr.files_changed),
                'url': review.pr.url
            },
            'metrics': {
                'overall_score': review.metrics.overall_score,
                'security_score': review.metrics.security_score,
                'complexity_score': review.metrics.complexity_score,
                'maintainability_score': review.metrics.maintainability_score,
                'style_score': review.metrics.style_score,
                'performance_score': review.metrics.performance_score,
                'lines_of_code': review.metrics.lines_of_code,
                'cyclomatic_complexity': review.metrics.cyclomatic_complexity
            },
            'issues': [
                {
                    'type': issue.type.value,
                    'severity': issue.severity.value,
                    'message': issue.message,
                    'file_path': issue.file_path,
                    'line_number': issue.line_number,
                    'column': issue.column,
                    'rule_id': issue.rule_id,
                    'suggestion': issue.suggestion
                }
                for issue in review.issues
            ],
            'recommendations': review.recommendations,
            'ai_suggestions': review.ai_suggestions,
            'analysis_info': {
                'reviewed_at': review.reviewed_at.isoformat(),
                'review_duration': review.review_duration
            }
        }
        
        return json.dumps(report_data, indent=2)
    
    def _generate_text_report(self, review: PRReview) -> str:
        """Generate plain text format report.
        
        Args:
            review: PRReview object
            
        Returns:
            Plain text formatted report
        """
        # Convert markdown to plain text (remove markdown syntax)
        markdown_report = self._generate_markdown_report(review)
        
        # Remove markdown syntax
        text_report = markdown_report.replace('#', '')
        text_report = text_report.replace('**', '')
        text_report = text_report.replace('*', '')
        text_report = text_report.replace('`', '')
        text_report = text_report.replace('|', ' ')
        text_report = text_report.replace('---', '=' * 50)
        
        return text_report
    
    def _count_issues_by_severity(self, issues) -> Dict[IssueSeverity, int]:
        """Count issues by severity level.
        
        Args:
            issues: List of CodeIssue objects
            
        Returns:
            Dictionary mapping severity to count
        """
        counts = {}
        for issue in issues:
            if issue.severity not in counts:
                counts[issue.severity] = 0
            counts[issue.severity] += 1
        return counts
    
    def _create_score_bar(self, score: float) -> str:
        """Create a visual score bar.
        
        Args:
            score: Score from 0.0 to 10.0
            
        Returns:
            ASCII art score bar
        """
        filled = int(score)
        empty = 10 - filled
        bar = '█' * filled + '░' * empty
        return f"Score: {score}/10  [{bar}]"
    
    def _get_grade(self, score: float) -> str:
        """Convert score to letter grade.
        
        Args:
            score: Score from 0.0 to 10.0
            
        Returns:
            Letter grade
        """
        if score >= 9.5:
            return 'A+'
        elif score >= 9.0:
            return 'A'
        elif score >= 8.5:
            return 'A-'
        elif score >= 8.0:
            return 'B+'
        elif score >= 7.5:
            return 'B'
        elif score >= 7.0:
            return 'B-'
        elif score >= 6.5:
            return 'C+'
        elif score >= 6.0:
            return 'C'
        elif score >= 5.5:
            return 'C-'
        elif score >= 5.0:
            return 'D+'
        elif score >= 4.5:
            return 'D'
        elif score >= 4.0:
            return 'D-'
        else:
            return 'F'
    
    def _get_quality_level(self, score: float) -> str:
        """Get quality level description.
        
        Args:
            score: Score from 0.0 to 10.0
            
        Returns:
            Quality level description
        """
        if score >= 9.0:
            return 'Excellent'
        elif score >= 8.0:
            return 'Good'
        elif score >= 7.0:
            return 'Acceptable'
        elif score >= 6.0:
            return 'Needs Improvement'
        elif score >= 4.0:
            return 'Poor'
        else:
            return 'Critical Issues'
    
    def _get_severity_description(self, severity: IssueSeverity) -> str:
        """Get description for severity level.
        
        Args:
            severity: IssueSeverity enum value
            
        Returns:
            Description string
        """
        descriptions = {
            IssueSeverity.CRITICAL: "Must be fixed before merging",
            IssueSeverity.HIGH: "Should be addressed soon",
            IssueSeverity.MEDIUM: "Consider fixing",
            IssueSeverity.LOW: "Minor improvements",
            IssueSeverity.INFO: "Informational only"
        }
        return descriptions.get(severity, "Unknown severity")
