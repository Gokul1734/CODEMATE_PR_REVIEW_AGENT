"""AI-powered suggestion engine for code improvements."""
import json
import re
from typing import List, Dict, Any, Optional
from .models import PullRequest, CodeIssue, IssueType, IssueSeverity


class AISuggestionEngine:
    """AI engine for generating code improvement suggestions."""
    
    def __init__(self, config: Dict[str, Any]):
        """Initialize the AI suggestion engine.
        
        Args:
            config: AI configuration dictionary
        """
        self.config = config
        self.enabled = config.get('enabled', False)
        self.provider = config.get('provider', 'openai')
        self.model = config.get('model', 'gpt-4')
        self.max_tokens = config.get('max_tokens', 2000)
        self.temperature = config.get('temperature', 0.3)
        
        self._client = None
        if self.enabled:
            self._initialize_client()
    
    def _initialize_client(self):
        """Initialize the AI client based on provider."""
        try:
            if self.provider == 'openai':
                import openai
                import os
                self._client = openai.OpenAI(
                    api_key=os.getenv('OPENAI_API_KEY')
                )
            elif self.provider == 'anthropic':
                import anthropic
                import os
                self._client = anthropic.Anthropic(
                    api_key=os.getenv('ANTHROPIC_API_KEY')
                )
        except ImportError as e:
            print(f"Warning: AI provider {self.provider} not available: {e}")
            self.enabled = False
        except Exception as e:
            print(f"Warning: Failed to initialize AI client: {e}")
            self.enabled = False
    
    def generate_suggestions(self, pr: PullRequest, issues: List[CodeIssue]) -> List[str]:
        """Generate AI-powered suggestions for the PR.
        
        Args:
            pr: PullRequest object
            issues: List of issues found in the PR
            
        Returns:
            List of suggestion strings
        """
        if not self.enabled or not self._client:
            return []
        
        try:
            # Prepare context for AI
            context = self._prepare_context(pr, issues)
            
            # Generate suggestions
            if self.provider == 'openai':
                return self._generate_openai_suggestions(context)
            elif self.provider == 'anthropic':
                return self._generate_anthropic_suggestions(context)
            
        except Exception as e:
            print(f"Error generating AI suggestions: {e}")
            return []
        
        return []
    
    def _prepare_context(self, pr: PullRequest, issues: List[CodeIssue]) -> Dict[str, Any]:
        """Prepare context for AI analysis.
        
        Args:
            pr: PullRequest object
            issues: List of issues found
            
        Returns:
            Context dictionary
        """
        # Summarize issues by type and severity
        issue_summary = {}
        for issue in issues:
            key = f"{issue.type.value}_{issue.severity.value}"
            if key not in issue_summary:
                issue_summary[key] = []
            issue_summary[key].append({
                'message': issue.message,
                'file': issue.file_path,
                'line': issue.line_number,
                'suggestion': issue.suggestion
            })
        
        # Get file changes summary
        files_summary = []
        for file_change in pr.files_changed[:10]:  # Limit to first 10 files
            files_summary.append({
                'filename': file_change.filename,
                'status': file_change.status,
                'additions': file_change.additions,
                'deletions': file_change.deletions,
                'content_preview': file_change.content[:500] if file_change.content else None
            })
        
        return {
            'pr_title': pr.title,
            'pr_description': pr.description,
            'author': pr.author,
            'files_changed': len(pr.files_changed),
            'issue_summary': issue_summary,
            'files_summary': files_summary
        }
    
    def _generate_openai_suggestions(self, context: Dict[str, Any]) -> List[str]:
        """Generate suggestions using OpenAI API.
        
        Args:
            context: Context dictionary
            
        Returns:
            List of suggestion strings
        """
        prompt = self._create_prompt(context)
        
        response = self._client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": "You are a senior software engineer reviewing a pull request. Provide constructive, actionable suggestions for improvement."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            max_tokens=self.max_tokens,
            temperature=self.temperature
        )
        
        suggestions_text = response.choices[0].message.content
        return self._parse_suggestions(suggestions_text)
    
    def _generate_anthropic_suggestions(self, context: Dict[str, Any]) -> List[str]:
        """Generate suggestions using Anthropic API.
        
        Args:
            context: Context dictionary
            
        Returns:
            List of suggestion strings
        """
        prompt = self._create_prompt(context)
        
        response = self._client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            temperature=self.temperature,
            messages=[
                {
                    "role": "user",
                    "content": f"You are a senior software engineer reviewing a pull request. Provide constructive, actionable suggestions for improvement.\n\n{prompt}"
                }
            ]
        )
        
        suggestions_text = response.content[0].text
        return self._parse_suggestions(suggestions_text)
    
    def _create_prompt(self, context: Dict[str, Any]) -> str:
        """Create prompt for AI analysis.
        
        Args:
            context: Context dictionary
            
        Returns:
            Prompt string
        """
        prompt = f"""
Please analyze this pull request and provide specific, actionable suggestions for improvement:

**Pull Request Details:**
- Title: {context['pr_title']}
- Description: {context['pr_description'][:200]}...
- Author: {context['author']}
- Files Changed: {context['files_changed']}

**Issues Found:**
"""
        
        for issue_type, issues in context['issue_summary'].items():
            prompt += f"\n{issue_type.replace('_', ' ').title()}:\n"
            for issue in issues[:3]:  # Limit to first 3 issues per type
                prompt += f"  - {issue['message']} (in {issue['file']})\n"
        
        prompt += """

**File Changes Summary:**
"""
        
        for file_info in context['files_summary'][:5]:  # Limit to first 5 files
            prompt += f"- {file_info['filename']} ({file_info['status']}, +{file_info['additions']}/-{file_info['deletions']})\n"
        
        prompt += """

Please provide 3-5 specific suggestions for improving this pull request, focusing on:
1. Code quality and maintainability
2. Security improvements
3. Performance optimizations
4. Best practices
5. Architecture considerations

Format your response as a numbered list of actionable suggestions.
"""
        
        return prompt
    
    def _parse_suggestions(self, suggestions_text: str) -> List[str]:
        """Parse AI response into suggestion list.
        
        Args:
            suggestions_text: Raw AI response text
            
        Returns:
            List of suggestion strings
        """
        suggestions = []
        
        # Split by lines and look for numbered items
        lines = suggestions_text.split('\n')
        current_suggestion = ""
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Check if line starts with a number
            if re.match(r'^\d+\.', line):
                if current_suggestion:
                    suggestions.append(current_suggestion.strip())
                current_suggestion = line
            elif current_suggestion:
                current_suggestion += " " + line
            else:
                # First suggestion might not be numbered
                current_suggestion = line
        
        # Add the last suggestion
        if current_suggestion:
            suggestions.append(current_suggestion.strip())
        
        # Clean up suggestions
        cleaned_suggestions = []
        for suggestion in suggestions:
            # Remove numbering
            cleaned = suggestion.lstrip('0123456789. ')
            if len(cleaned) > 20:  # Only keep substantial suggestions
                cleaned_suggestions.append(cleaned)
        
        return cleaned_suggestions[:5]  # Limit to 5 suggestions
    
    def generate_code_suggestion(self, file_content: str, issue: CodeIssue) -> Optional[str]:
        """Generate a specific code improvement suggestion.
        
        Args:
            file_content: Content of the file with the issue
            issue: CodeIssue object
            
        Returns:
            Code suggestion string or None
        """
        if not self.enabled or not self._client:
            return None
        
        try:
            # Get context around the issue
            lines = file_content.split('\n')
            start_line = max(0, issue.line_number - 5)
            end_line = min(len(lines), issue.line_number + 5)
            context_lines = lines[start_line:end_line]
            
            prompt = f"""
Please suggest an improvement for this code issue:

**Issue:** {issue.message}
**Type:** {issue.type.value}
**Severity:** {issue.severity.value}
**File:** {issue.file_path}
**Line:** {issue.line_number}

**Code Context:**
```
{chr(10).join(f"{start_line + i + 1}: {line}" for i, line in enumerate(context_lines))}
```

Please provide a specific code improvement or refactoring suggestion. 
Keep it concise and actionable.
"""
            
            if self.provider == 'openai':
                response = self._client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {
                            "role": "system",
                            "content": "You are a senior software engineer. Provide specific, actionable code improvement suggestions."
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    max_tokens=300,
                    temperature=0.2
                )
                return response.choices[0].message.content.strip()
            
            elif self.provider == 'anthropic':
                response = self._client.messages.create(
                    model=self.model,
                    max_tokens=300,
                    temperature=0.2,
                    messages=[
                        {
                            "role": "user",
                            "content": f"You are a senior software engineer. Provide specific, actionable code improvement suggestions.\n\n{prompt}"
                        }
                    ]
                )
                return response.content[0].text.strip()
            
        except Exception as e:
            print(f"Error generating code suggestion: {e}")
            return None
        
        return None
