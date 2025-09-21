# 🔍 PR Review Agent

A comprehensive Python-based pull request analysis tool that provides automated code review for multiple git platforms with AI-powered suggestions.

## ✨ Features

### 🎯 Core Features
- **Multi-Platform Support**: Works with GitHub, GitLab, and Bitbucket
- **Comprehensive Analysis**: Code quality, security, complexity, style, and performance checks
- **AI-Powered Suggestions**: Optional integration with OpenAI GPT-4 or Anthropic Claude
- **Detailed Scoring**: 10-point scoring system with weighted categories
- **Multiple Output Formats**: Markdown, HTML, JSON, and plain text reports
- **Inline Comments**: Post review comments directly to PRs

### 🔧 Analysis Categories

1. **Security Analysis** 🔒
   - Vulnerability detection using Bandit
   - Pattern-based security checks
   - Hardcoded secrets detection
   - SQL injection and XSS prevention

2. **Code Quality** 📝
   - Pylint and Flake8 integration
   - Best practices enforcement
   - Bug detection
   - Maintainability assessment

3. **Complexity Analysis** 🔧
   - Cyclomatic complexity using Radon
   - Function and class length checks
   - Nesting depth analysis
   - Refactoring suggestions

4. **Style Compliance** 🎨
   - PEP 8 compliance for Python
   - Consistent formatting checks
   - Naming convention validation
   - Import organization

5. **Performance Optimization** ⚡
   - Algorithm complexity detection
   - Memory usage analysis
   - Performance anti-patterns
   - Optimization suggestions

## 🚀 Quick Start

### 🐳 Docker Deployment (Recommended)

1. **Clone and setup**:
```bash
git clone https://github.com/your-username/pr-review-agent.git
cd pr-review-agent
```

2. **Quick start with script**:
```bash
# Linux/Mac
./start.sh

# Windows
start.bat
```

3. **Manual Docker setup**:
```bash
# Copy environment template
cp env.example .env
# Edit .env with your tokens

# Start all services
docker-compose up -d

# Access the application
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/api/docs
```

### 🖥️ Local Development

#### Backend Setup
```bash
# Install Python dependencies
pip install -r requirements.txt

# Configure environment
export GITHUB_TOKEN="your_github_token"
export OPENAI_API_KEY="your_openai_key"  # Optional

# Start backend
python -m uvicorn api.main:app --reload --port 8000
```

#### Frontend Setup
```bash
# Install Node.js dependencies
cd FRONTEND
npm install

# Configure environment
echo "NEXT_PUBLIC_API_URL=http://localhost:8000/api" > .env.local

# Start frontend
npm run dev
```

### 🎯 Using the Application

1. **Web Interface** (Recommended):
   - Open http://localhost:3000
   - Click "Analyze PR" button
   - Enter repository details
   - View real-time analysis results

2. **Command Line Interface**:
```bash
# Analyze a GitHub PR
python main.py analyze github owner/repo 123

# With AI suggestions
python main.py analyze github owner/repo 123 --ai

# Generate reports
python main.py analyze github owner/repo 123 --format html --output report.html
```

## 📋 Detailed Usage

### Command Line Interface

```bash
# Check configuration
python main.py config-check

# Test server connections
python main.py test-connection github

# Analyze with different formats
python main.py analyze gitlab group/project 456 --format json --output results.json

# Enable verbose output
python main.py --verbose analyze github owner/repo 789
```

### Configuration Options

The `config.yaml` file supports extensive customization:

```yaml
# Git server configurations
servers:
  github:
    enabled: true
    base_url: "https://api.github.com"
    token_env: "GITHUB_TOKEN"
  gitlab:
    enabled: true
    base_url: "https://gitlab.com"
    token_env: "GITLAB_TOKEN"
  bitbucket:
    enabled: true
    base_url: "https://api.bitbucket.org/2.0"
    token_env: "BITBUCKET_TOKEN"

# Review settings
review:
  quality_checks:
    - "complexity"
    - "maintainability" 
    - "security"
    - "style"
    - "performance"
  
  # Scoring weights (must sum to 1.0)
  scoring:
    complexity: 0.25
    maintainability: 0.25
    security: 0.30
    style: 0.10
    performance: 0.10
  
  # AI integration
  ai:
    enabled: true
    provider: "openai"  # or "anthropic"
    model: "gpt-4"
    max_tokens: 2000
    temperature: 0.3

# Output settings
output:
  format: "markdown"
  include_scores: true
  include_suggestions: true
  inline_comments: true

# File patterns
patterns:
  include:
    - "*.py"
    - "*.js"
    - "*.ts"
    - "*.java"
    - "*.cpp"
    - "*.c"
    - "*.go"
    - "*.rs"
  exclude:
    - "*.min.js"
    - "*.bundle.js"
    - "node_modules/*"
    - "venv/*"
    - "__pycache__/*"
```

## 🏗️ Architecture

### System Overview

The PR Review Agent consists of three main components:

```
┌─────────────────────┐    ┌─────────────────────┐    ┌─────────────────────┐
│                     │    │                     │    │                     │
│   React Frontend    │◄──►│   FastAPI Backend   │◄──►│   External APIs     │
│   (Next.js)         │    │   (Python)          │    │   (GitHub/GitLab)   │
│                     │    │                     │    │                     │
│ • Dashboard         │    │ • PR Analysis       │    │ • Git Repositories  │
│ • Real-time UI      │    │ • Code Quality      │    │ • AI Services       │
│ • Analysis Results  │    │ • AI Integration    │    │ • Static Analysis   │
│                     │    │                     │    │                     │
└─────────────────────┘    └─────────────────────┘    └─────────────────────┘
         │                           │                           │
         └───────────────────────────┼───────────────────────────┘
                                     │
                            ┌─────────────────────┐
                            │                     │
                            │   Docker/Nginx      │
                            │   (Optional)        │
                            │                     │
                            │ • Load Balancing    │
                            │ • SSL Termination   │
                            │ • Static Files      │
                            │                     │
                            └─────────────────────┘
```

### Project Structure

```
pr-review-agent/
├── src/
│   ├── __init__.py
│   ├── models.py              # Data models and schemas
│   ├── config_loader.py       # Configuration management
│   ├── pr_analyzer.py         # Main analysis orchestrator
│   ├── cli.py                 # Command line interface
│   ├── git_providers/         # Git server integrations
│   │   ├── __init__.py
│   │   ├── base.py           # Abstract base provider
│   │   ├── github.py         # GitHub API integration
│   │   ├── gitlab.py         # GitLab API integration
│   │   └── bitbucket.py      # Bitbucket API integration
│   └── analyzers/            # Code analysis modules
│       ├── __init__.py
│       ├── base.py           # Abstract base analyzer
│       ├── code_quality.py   # Quality analysis
│       ├── security.py       # Security analysis
│       ├── complexity.py     # Complexity analysis
│       ├── style.py          # Style analysis
│       └── performance.py    # Performance analysis
├── ai_suggestions.py         # AI-powered suggestions
├── scoring.py               # Scoring engine
├── report_generator.py      # Report generation
├── main.py                  # Entry point
├── config.yaml              # Configuration file
├── requirements.txt         # Dependencies
├── setup.py                # Installation script
└── README.md               # This file
```

### Key Components

1. **PR Analyzer**: Orchestrates the entire analysis process
2. **Git Providers**: Handle API interactions with different git platforms
3. **Analyzers**: Perform specific types of code analysis
4. **AI Engine**: Generates intelligent suggestions using LLMs
5. **Scoring Engine**: Calculates quality scores with configurable weights
6. **Report Generator**: Creates formatted reports in multiple formats

## 🔌 API Integration

### Supported Git Platforms

| Platform | Features | Authentication |
|----------|----------|----------------|
| **GitHub** | ✅ PRs, Files, Comments | Personal Access Token |
| **GitLab** | ✅ MRs, Files, Comments | Personal Access Token |
| **Bitbucket** | ✅ PRs, Files, Comments | App Password |

### AI Providers

| Provider | Models | Features |
|----------|--------|----------|
| **OpenAI** | GPT-4, GPT-3.5 | Code suggestions, explanations |
| **Anthropic** | Claude-3 | Code analysis, recommendations |

## 📊 Scoring System

The scoring system uses weighted categories to calculate an overall quality score:

- **Security (30%)**: Critical for production code
- **Complexity (25%)**: Maintainability impact
- **Maintainability (25%)**: Long-term code health
- **Performance (10%)**: Runtime efficiency
- **Style (10%)**: Code consistency

### Score Interpretation

| Score | Grade | Quality Level | Action |
|-------|-------|---------------|--------|
| 9.5-10 | A+ | Excellent | ✅ Ready to merge |
| 9.0-9.4 | A | Excellent | ✅ Ready to merge |
| 8.5-8.9 | A- | Good | ✅ Minor suggestions |
| 8.0-8.4 | B+ | Good | ✅ Minor suggestions |
| 7.0-7.9 | B/B- | Acceptable | 🟡 Consider improvements |
| 6.0-6.9 | C+/C/C- | Needs work | 🟡 Address issues |
| 4.0-5.9 | D+/D/D- | Poor | ❌ Significant changes needed |
| 0-3.9 | F | Critical | ❌ Major rework required |

## 🛠️ Development

### Setting Up Development Environment

```bash
# Clone repository
git clone https://github.com/your-username/pr-review-agent.git
cd pr-review-agent

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install development dependencies
pip install -r requirements.txt
pip install -e .

# Run tests
python -m pytest tests/

# Run linting
flake8 src/
pylint src/
```

### Adding New Analyzers

1. Create a new analyzer class inheriting from `BaseAnalyzer`
2. Implement required methods: `analyze_file()` and `get_score()`
3. Register the analyzer in `pr_analyzer.py`

```python
from .analyzers.base import BaseAnalyzer

class CustomAnalyzer(BaseAnalyzer):
    def analyze_file(self, file_change: FileChange) -> List[CodeIssue]:
        # Implement your analysis logic
        pass
    
    def get_score(self, issues: List[CodeIssue], lines_of_code: int) -> float:
        # Calculate quality score
        pass
```

### Adding New Git Providers

1. Create a new provider class inheriting from `BaseGitProvider`
2. Implement all abstract methods
3. Register the provider in `pr_analyzer.py`

```python
from .git_providers.base import BaseGitProvider

class CustomProvider(BaseGitProvider):
    def get_pull_request(self, repo_owner: str, repo_name: str, pr_number: int) -> Optional[PullRequest]:
        # Implement PR fetching logic
        pass
    
    # Implement other required methods...
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Commit your changes: `git commit -m 'Add amazing feature'`
4. Push to the branch: `git push origin feature/amazing-feature`
5. Open a Pull Request

### Code Style

- Follow PEP 8 for Python code
- Use type hints for all functions
- Write comprehensive docstrings
- Add tests for new features
- Maintain backwards compatibility

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Static Analysis Tools**: Pylint, Flake8, Bandit, Radon
- **AI Providers**: OpenAI, Anthropic
- **Git Platforms**: GitHub, GitLab, Bitbucket APIs
- **Python Libraries**: Requests, Click, PyYAML, Pydantic

## 📞 Support

- 📧 Email: support@prreviewagent.com
- 🐛 Issues: [GitHub Issues](https://github.com/your-username/pr-review-agent/issues)
- 📖 Wiki: [Documentation](https://github.com/your-username/pr-review-agent/wiki)
- 💬 Discussions: [GitHub Discussions](https://github.com/your-username/pr-review-agent/discussions)

## 🗺️ Roadmap

### Upcoming Features

- [ ] **IDE Integrations**: VS Code, PyCharm extensions
- [ ] **CI/CD Plugins**: GitHub Actions, GitLab CI, Jenkins
- [ ] **Custom Rules**: User-defined analysis rules
- [ ] **Team Analytics**: Aggregate team code quality metrics
- [ ] **Machine Learning**: Learn from team preferences
- [ ] **More Languages**: Java, C#, Ruby, PHP support
- [ ] **Database Integration**: Store historical analysis data
- [ ] **Web Dashboard**: Browser-based analysis interface

### Version History

- **v1.0.0**: Initial release with core features
- **v0.9.0**: Beta release with AI integration
- **v0.8.0**: Alpha release with multi-platform support

---

Made with ❤️ by the PR Review Agent Team
