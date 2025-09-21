"""Main PR analyzer that orchestrates all analysis components."""
import time
from typing import List, Dict, Any, Optional
from .models import (
    PullRequest, PRReview, QualityMetrics, CodeIssue, ReviewComment,
    IssueType, IssueSeverity, ServerType
)
from .git_providers import GitHubProvider, GitLabProvider, BitbucketProvider
from .analyzers import (
    CodeQualityAnalyzer, SecurityAnalyzer, ComplexityAnalyzer,
    StyleAnalyzer, PerformanceAnalyzer
)
from .ai_suggestions import AISuggestionEngine
from .scoring import ScoringEngine
from .report_generator import ReportGenerator


class PRAnalyzer:
    """Main PR analyzer class that coordinates all analysis components."""
    
    def __init__(self, config: Dict[str, Any]):
        """Initialize the PR analyzer.
        
        Args:
            config: Configuration dictionary
        """
        self.config = config
        self.providers = self._initialize_providers()
        self.analyzers = self._initialize_analyzers()
        self.ai_engine = AISuggestionEngine(config.get('review', {}).get('ai', {}))
        self.scoring_engine = ScoringEngine(config.get('review', {}).get('scoring', {}))
        self.report_generator = ReportGenerator(config.get('output', {}))
    
    def _initialize_providers(self) -> Dict[str, Any]:
        """Initialize git providers based on configuration.
        
        Returns:
            Dictionary of initialized providers
        """
        providers = {}
        
        server_configs = self.config.get('servers', {})
        
        for server_name, server_config in server_configs.items():
            if not server_config.get('enabled', False):
                continue
            
            token = server_config.get('token')
            if not token and server_config.get('token_env'):
                import os
                token = os.getenv(server_config['token_env'])
            
            if not token:
                print(f"Warning: No token found for {server_name}")
                continue
            
            base_url = server_config['base_url']
            
            if server_name == 'github':
                providers[server_name] = GitHubProvider(base_url, token)
            elif server_name == 'gitlab':
                providers[server_name] = GitLabProvider(base_url, token)
            elif server_name == 'bitbucket':
                providers[server_name] = BitbucketProvider(base_url, token)
        
        return providers
    
    def _initialize_analyzers(self) -> Dict[str, Any]:
        """Initialize code analyzers.
        
        Returns:
            Dictionary of initialized analyzers
        """
        return {
            'quality': CodeQualityAnalyzer(self.config),
            'security': SecurityAnalyzer(self.config),
            'complexity': ComplexityAnalyzer(self.config),
            'style': StyleAnalyzer(self.config),
            'performance': PerformanceAnalyzer(self.config)
        }
    
    def analyze_pr(self, server_type: str, repo_owner: str, repo_name: str, pr_number: int) -> Optional[PRReview]:
        """Analyze a pull request.
        
        Args:
            server_type: Type of git server (github, gitlab, bitbucket)
            repo_owner: Repository owner/organization
            repo_name: Repository name
            pr_number: Pull request number
            
        Returns:
            PRReview object with analysis results or None if failed
        """
        start_time = time.time()
        
        # Get the appropriate provider
        provider = self.providers.get(server_type)
        if not provider:
            print(f"Error: Provider for {server_type} not configured or available")
            return None
        
        # Fetch the pull request
        print(f"Fetching PR #{pr_number} from {server_type}...")
        pr = provider.get_pull_request(repo_owner, repo_name, pr_number)
        if not pr:
            print(f"Error: Could not fetch PR #{pr_number}")
            return None
        
        print(f"Analyzing {len(pr.files_changed)} changed files...")
        
        # Analyze all files
        all_issues = []
        total_lines_of_code = 0
        
        for file_change in pr.files_changed:
            if not self._should_analyze_file(file_change.filename):
                continue
            
            print(f"  Analyzing {file_change.filename}...")
            
            # Count lines of code
            if file_change.content:
                total_lines_of_code += self._count_lines_of_code(file_change.content)
            
            # Run all analyzers
            for analyzer_name, analyzer in self.analyzers.items():
                if analyzer_name in self.config.get('review', {}).get('quality_checks', []):
                    issues = analyzer.analyze_file(file_change)
                    all_issues.extend(issues)
        
        # Calculate quality metrics
        metrics = self._calculate_metrics(all_issues, total_lines_of_code)
        
        # Generate review comments
        comments = self._generate_comments(all_issues)
        
        # Get AI suggestions if enabled
        ai_suggestions = []
        if self.config.get('review', {}).get('ai', {}).get('enabled', False):
            print("Generating AI suggestions...")
            ai_suggestions = self.ai_engine.generate_suggestions(pr, all_issues)
        
        # Generate summary and recommendations
        summary = self._generate_summary(pr, metrics, all_issues)
        recommendations = self._generate_recommendations(all_issues, metrics)
        
        # Create review object
        review = PRReview(
            pr=pr,
            issues=all_issues,
            metrics=metrics,
            comments=comments,
            summary=summary,
            recommendations=recommendations,
            ai_suggestions=ai_suggestions,
            review_duration=time.time() - start_time
        )
        
        print(f"Analysis completed in {review.review_duration:.2f} seconds")
        print(f"Found {len(all_issues)} issues across {len(pr.files_changed)} files")
        print(f"Overall score: {metrics.overall_score}/10")
        
        return review
    
    def _should_analyze_file(self, filename: str) -> bool:
        """Check if a file should be analyzed based on patterns.
        
        Args:
            filename: Name of the file
            
        Returns:
            True if the file should be analyzed
        """
        import fnmatch
        
        patterns = self.config.get('patterns', {})
        include_patterns = patterns.get('include', [])
        exclude_patterns = patterns.get('exclude', [])
        
        # Check exclude patterns first
        for pattern in exclude_patterns:
            if fnmatch.fnmatch(filename, pattern):
                return False
        
        # Check include patterns
        for pattern in include_patterns:
            if fnmatch.fnmatch(filename, pattern):
                return True
        
        return False
    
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
    
    def _calculate_metrics(self, issues: List[CodeIssue], lines_of_code: int) -> QualityMetrics:
        """Calculate quality metrics based on issues found.
        
        Args:
            issues: List of all issues found
            lines_of_code: Total lines of code analyzed
            
        Returns:
            QualityMetrics object
        """
        # Separate issues by type
        quality_issues = [i for i in issues if i.type in [IssueType.BUG, IssueType.BEST_PRACTICE]]
        security_issues = [i for i in issues if i.type == IssueType.SECURITY]
        complexity_issues = [i for i in issues if i.type == IssueType.COMPLEXITY]
        style_issues = [i for i in issues if i.type == IssueType.STYLE]
        performance_issues = [i for i in issues if i.type == IssueType.PERFORMANCE]
        
        # Calculate individual scores
        quality_score = self.analyzers['quality'].get_score(quality_issues, lines_of_code)
        security_score = self.analyzers['security'].get_score(security_issues, lines_of_code)
        complexity_score = self.analyzers['complexity'].get_score(complexity_issues, lines_of_code)
        style_score = self.analyzers['style'].get_score(style_issues, lines_of_code)
        performance_score = self.analyzers['performance'].get_score(performance_issues, lines_of_code)
        
        # Calculate overall score using weights
        overall_score = self.scoring_engine.calculate_overall_score({
            'quality': quality_score,
            'security': security_score,
            'complexity': complexity_score,
            'style': style_score,
            'performance': performance_score
        })
        
        # Calculate cyclomatic complexity (simplified)
        cyclomatic_complexity = len(complexity_issues) * 2  # Rough estimate
        
        return QualityMetrics(
            complexity_score=complexity_score,
            maintainability_score=quality_score,
            security_score=security_score,
            style_score=style_score,
            performance_score=performance_score,
            overall_score=overall_score,
            lines_of_code=lines_of_code,
            cyclomatic_complexity=cyclomatic_complexity
        )
    
    def _generate_comments(self, issues: List[CodeIssue]) -> List[ReviewComment]:
        """Generate review comments from issues.
        
        Args:
            issues: List of issues found
            
        Returns:
            List of ReviewComment objects
        """
        comments = []
        
        for issue in issues:
            comment = ReviewComment(
                file_path=issue.file_path,
                line_number=issue.line_number,
                message=issue.message,
                type=issue.type,
                severity=issue.severity,
                suggestion=issue.suggestion
            )
            comments.append(comment)
        
        return comments
    
    def _generate_summary(self, pr: PullRequest, metrics: QualityMetrics, issues: List[CodeIssue]) -> str:
        """Generate a summary of the PR analysis.
        
        Args:
            pr: PullRequest object
            metrics: QualityMetrics object
            issues: List of issues found
            
        Returns:
            Summary text
        """
        critical_issues = len([i for i in issues if i.severity == IssueSeverity.CRITICAL])
        high_issues = len([i for i in issues if i.severity == IssueSeverity.HIGH])
        medium_issues = len([i for i in issues if i.severity == IssueSeverity.MEDIUM])
        low_issues = len([i for i in issues if i.severity == IssueSeverity.LOW])
        
        summary = f"""## PR Analysis Summary
        
**Pull Request:** {pr.title}
**Author:** {pr.author}
**Files Changed:** {len(pr.files_changed)}
**Lines of Code:** {metrics.lines_of_code}
**Overall Score:** {metrics.overall_score}/10

### Issue Breakdown
- 🔴 Critical: {critical_issues}
- 🟠 High: {high_issues}
- 🟡 Medium: {medium_issues}
- 🟢 Low: {low_issues}

### Quality Scores
- **Security:** {metrics.security_score}/10
- **Complexity:** {metrics.complexity_score}/10
- **Maintainability:** {metrics.maintainability_score}/10
- **Style:** {metrics.style_score}/10
- **Performance:** {metrics.performance_score}/10
"""
        
        return summary
    
    def _generate_recommendations(self, issues: List[CodeIssue], metrics: QualityMetrics) -> List[str]:
        """Generate recommendations based on analysis results.
        
        Args:
            issues: List of issues found
            metrics: QualityMetrics object
            
        Returns:
            List of recommendation strings
        """
        recommendations = []
        
        # Security recommendations
        security_issues = [i for i in issues if i.type == IssueType.SECURITY]
        if security_issues:
            critical_security = len([i for i in security_issues if i.severity == IssueSeverity.CRITICAL])
            if critical_security > 0:
                recommendations.append(f"🔴 Address {critical_security} critical security issues before merging")
            else:
                recommendations.append("🟡 Review and address security vulnerabilities")
        
        # Complexity recommendations
        if metrics.complexity_score < 7:
            recommendations.append("🟡 Consider refactoring complex functions to improve maintainability")
        
        # Performance recommendations
        if metrics.performance_score < 7:
            recommendations.append("🟡 Review performance issues to optimize code efficiency")
        
        # Style recommendations
        if metrics.style_score < 8:
            recommendations.append("🟢 Address style issues to improve code consistency")
        
        # Overall recommendations
        if metrics.overall_score >= 8:
            recommendations.append("✅ Good code quality - ready for review")
        elif metrics.overall_score >= 6:
            recommendations.append("🟡 Code quality is acceptable but could be improved")
        else:
            recommendations.append("🔴 Code quality needs significant improvement before merging")
        
        return recommendations
    
    def generate_report(self, review: PRReview, format: str = "markdown") -> str:
        """Generate a formatted report of the PR analysis.
        
        Args:
            review: PRReview object
            format: Output format (markdown, html, json)
            
        Returns:
            Formatted report string
        """
        return self.report_generator.generate_report(review, format)
    
    def post_review_comments(self, server_type: str, repo_owner: str, repo_name: str, 
                           pr_number: int, review: PRReview) -> bool:
        """Post review comments to the PR.
        
        Args:
            server_type: Type of git server
            repo_owner: Repository owner/organization
            repo_name: Repository name
            pr_number: Pull request number
            review: PRReview object with comments to post
            
        Returns:
            True if successful, False otherwise
        """
        provider = self.providers.get(server_type)
        if not provider:
            return False
        
        try:
            # Post summary comment
            summary_posted = provider.post_review_comment(
                repo_owner, repo_name, pr_number, review.summary
            )
            
            if not summary_posted:
                return False
            
            # Post inline comments if enabled
            if self.config.get('output', {}).get('inline_comments', False):
                for comment in review.comments[:10]:  # Limit to first 10 comments
                    provider.post_review_comment(
                        repo_owner, repo_name, pr_number,
                        f"**{comment.severity.value.upper()}:** {comment.message}",
                        comment.file_path,
                        comment.line_number
                    )
            
            return True
            
        except Exception as e:
            print(f"Error posting review comments: {e}")
            return False
