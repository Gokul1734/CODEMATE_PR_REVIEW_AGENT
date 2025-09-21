"""Configuration loader for PR Review Agent."""
import os
import yaml
from typing import Dict, Any, Optional
from .models import Config, ServerConfig, ReviewConfig


class ConfigLoader:
    """Loads and manages configuration for the PR Review Agent."""
    
    def __init__(self, config_path: Optional[str] = None):
        """Initialize the config loader.
        
        Args:
            config_path: Path to configuration file
        """
        self.config_path = config_path or 'config.yaml'
        self._config = None
    
    def load_config(self) -> Config:
        """Load configuration from file and environment variables.
        
        Returns:
            Config object with loaded configuration
        """
        if self._config is not None:
            return self._config
        
        # Load from file
        config_data = self._load_from_file()
        
        # Override with environment variables
        config_data = self._apply_env_overrides(config_data)
        
        # Validate and create Config object
        self._config = self._create_config_object(config_data)
        
        return self._config
    
    def _load_from_file(self) -> Dict[str, Any]:
        """Load configuration from YAML file.
        
        Returns:
            Configuration dictionary
        """
        if not os.path.exists(self.config_path):
            print(f"Warning: Config file {self.config_path} not found, using defaults")
            return self._get_default_config()
        
        try:
            with open(self.config_path, 'r') as f:
                config_data = yaml.safe_load(f)
                return config_data or {}
        except Exception as e:
            print(f"Error loading config file: {e}")
            return self._get_default_config()
    
    def _apply_env_overrides(self, config_data: Dict[str, Any]) -> Dict[str, Any]:
        """Apply environment variable overrides to configuration.
        
        Args:
            config_data: Base configuration dictionary
            
        Returns:
            Configuration dictionary with environment overrides
        """
        # Server tokens from environment
        servers = config_data.get('servers', {})
        
        for server_name, server_config in servers.items():
            token_env = server_config.get('token_env')
            if token_env:
                token = os.getenv(token_env)
                if token:
                    server_config['token'] = token
        
        # AI API keys
        ai_config = config_data.get('review', {}).get('ai', {})
        if ai_config.get('provider') == 'openai':
            openai_key = os.getenv('OPENAI_API_KEY')
            if openai_key:
                ai_config['api_key'] = openai_key
        elif ai_config.get('provider') == 'anthropic':
            anthropic_key = os.getenv('ANTHROPIC_API_KEY')
            if anthropic_key:
                ai_config['api_key'] = anthropic_key
        
        # Other environment overrides
        env_overrides = {
            'PR_REVIEW_LOG_LEVEL': ['logging', 'level'],
            'PR_REVIEW_OUTPUT_FORMAT': ['output', 'format'],
            'PR_REVIEW_AI_ENABLED': ['review', 'ai', 'enabled'],
            'PR_REVIEW_AI_MODEL': ['review', 'ai', 'model'],
        }
        
        for env_var, config_path in env_overrides.items():
            value = os.getenv(env_var)
            if value is not None:
                self._set_nested_value(config_data, config_path, self._convert_env_value(value))
        
        return config_data
    
    def _create_config_object(self, config_data: Dict[str, Any]) -> Config:
        """Create Config object from configuration dictionary.
        
        Args:
            config_data: Configuration dictionary
            
        Returns:
            Config object
        """
        # Create server configs
        servers = {}
        for server_name, server_data in config_data.get('servers', {}).items():
            servers[server_name] = ServerConfig(**server_data)
        
        # Create review config
        review_data = config_data.get('review', {})
        review_config = ReviewConfig(**review_data)
        
        # Create main config
        config = Config(
            servers=servers,
            review=review_config,
            output=config_data.get('output', {}),
            patterns=config_data.get('patterns', {})
        )
        
        return config
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration.
        
        Returns:
            Default configuration dictionary
        """
        return {
            'servers': {
                'github': {
                    'enabled': True,
                    'base_url': 'https://api.github.com',
                    'token_env': 'GITHUB_TOKEN'
                },
                'gitlab': {
                    'enabled': False,
                    'base_url': 'https://gitlab.com',
                    'token_env': 'GITLAB_TOKEN'
                },
                'bitbucket': {
                    'enabled': False,
                    'base_url': 'https://api.bitbucket.org/2.0',
                    'token_env': 'BITBUCKET_TOKEN'
                }
            },
            'review': {
                'quality_checks': ['complexity', 'maintainability', 'security', 'style', 'performance'],
                'scoring': {
                    'complexity': 0.25,
                    'maintainability': 0.25,
                    'security': 0.30,
                    'style': 0.10,
                    'performance': 0.10
                },
                'ai': {
                    'enabled': False,
                    'provider': 'openai',
                    'model': 'gpt-4',
                    'max_tokens': 2000,
                    'temperature': 0.3
                }
            },
            'output': {
                'format': 'markdown',
                'include_scores': True,
                'include_suggestions': True,
                'inline_comments': False
            },
            'patterns': {
                'include': ['*.py', '*.js', '*.ts', '*.java', '*.cpp', '*.c', '*.go', '*.rs'],
                'exclude': ['*.min.js', '*.bundle.js', 'node_modules/*', 'venv/*', '__pycache__/*', '*.pyc']
            }
        }
    
    def _set_nested_value(self, data: Dict[str, Any], path: list, value: Any):
        """Set a nested value in a dictionary.
        
        Args:
            data: Dictionary to modify
            path: List of keys representing the path
            value: Value to set
        """
        current = data
        for key in path[:-1]:
            if key not in current:
                current[key] = {}
            current = current[key]
        current[path[-1]] = value
    
    def _convert_env_value(self, value: str) -> Any:
        """Convert environment variable string to appropriate type.
        
        Args:
            value: Environment variable value
            
        Returns:
            Converted value
        """
        # Convert boolean strings
        if value.lower() in ('true', 'yes', '1', 'on'):
            return True
        elif value.lower() in ('false', 'no', '0', 'off'):
            return False
        
        # Try to convert to number
        try:
            if '.' in value:
                return float(value)
            else:
                return int(value)
        except ValueError:
            pass
        
        # Return as string
        return value
    
    def save_config(self, config: Config, path: Optional[str] = None):
        """Save configuration to file.
        
        Args:
            config: Config object to save
            path: Optional path to save to (defaults to current config path)
        """
        save_path = path or self.config_path
        
        # Convert Config object to dictionary
        config_data = {
            'servers': {
                name: {
                    'enabled': server.enabled,
                    'base_url': server.base_url,
                    'token_env': server.token_env
                }
                for name, server in config.servers.items()
            },
            'review': {
                'quality_checks': config.review.quality_checks,
                'scoring': config.review.scoring,
                'ai': config.review.ai
            },
            'output': config.output,
            'patterns': config.patterns
        }
        
        try:
            with open(save_path, 'w') as f:
                yaml.dump(config_data, f, default_flow_style=False, indent=2)
            print(f"Configuration saved to {save_path}")
        except Exception as e:
            print(f"Error saving config: {e}")
    
    def validate_config(self, config: Config) -> list:
        """Validate configuration and return any issues.
        
        Args:
            config: Config object to validate
            
        Returns:
            List of validation error messages
        """
        errors = []
        
        # Check if at least one server is enabled
        enabled_servers = [name for name, server in config.servers.items() if server.enabled]
        if not enabled_servers:
            errors.append("No servers are enabled")
        
        # Check server tokens
        for name, server in config.servers.items():
            if server.enabled and not server.token and not server.token_env:
                errors.append(f"Server '{name}' is enabled but has no token or token_env")
        
        # Check scoring weights sum to 1.0
        total_weight = sum(config.review.scoring.values())
        if abs(total_weight - 1.0) > 0.01:
            errors.append(f"Scoring weights sum to {total_weight}, should sum to 1.0")
        
        # Check AI configuration
        if config.review.ai.get('enabled', False):
            provider = config.review.ai.get('provider')
            if provider not in ['openai', 'anthropic']:
                errors.append(f"Unsupported AI provider: {provider}")
        
        return errors
