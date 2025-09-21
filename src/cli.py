"""Command line interface for PR Review Agent."""
import click
import os
import sys
from typing import Optional
from .config_loader import ConfigLoader
from .pr_analyzer import PRAnalyzer
from .models import ServerType


@click.group()
@click.option('--config', '-c', help='Path to configuration file', default='config.yaml')
@click.option('--verbose', '-v', is_flag=True, help='Enable verbose output')
@click.pass_context
def cli(ctx, config: str, verbose: bool):
    """PR Review Agent - Analyze pull requests for code quality, security, and best practices."""
    ctx.ensure_object(dict)
    ctx.obj['config_path'] = config
    ctx.obj['verbose'] = verbose
    
    if verbose:
        click.echo("PR Review Agent starting...")


@cli.command()
@click.argument('server_type', type=click.Choice(['github', 'gitlab', 'bitbucket']))
@click.argument('repo_owner')
@click.argument('repo_name') 
@click.argument('pr_number', type=int)
@click.option('--output', '-o', help='Output file path')
@click.option('--format', '-f', type=click.Choice(['markdown', 'html', 'json', 'text']), 
              default='markdown', help='Output format')
@click.option('--post-comments', is_flag=True, help='Post review comments to PR')
@click.option('--ai', is_flag=True, help='Enable AI suggestions')
@click.pass_context
def analyze(ctx, server_type: str, repo_owner: str, repo_name: str, pr_number: int,
           output: Optional[str], format: str, post_comments: bool, ai: bool):
    """Analyze a pull request for code quality issues."""
    
    try:
        # Load configuration
        config_loader = ConfigLoader(ctx.obj['config_path'])
        config = config_loader.load_config()
        
        # Validate configuration
        errors = config_loader.validate_config(config)
        if errors:
            click.echo("Configuration errors:")
            for error in errors:
                click.echo(f"  - {error}")
            sys.exit(1)
        
        # Override AI setting if specified
        if ai:
            config.review.ai['enabled'] = True
        
        # Initialize analyzer
        analyzer = PRAnalyzer(config.dict())
        
        # Check if server is enabled
        if server_type not in analyzer.providers:
            click.echo(f"Error: {server_type} provider is not configured or enabled")
            sys.exit(1)
        
        # Analyze PR
        click.echo(f"Analyzing PR #{pr_number} from {server_type}:{repo_owner}/{repo_name}...")
        
        review = analyzer.analyze_pr(server_type, repo_owner, repo_name, pr_number)
        
        if not review:
            click.echo("Failed to analyze PR")
            sys.exit(1)
        
        # Generate report
        report = analyzer.generate_report(review, format)
        
        # Output report
        if output:
            with open(output, 'w') as f:
                f.write(report)
            click.echo(f"Report saved to {output}")
        else:
            click.echo(report)
        
        # Post comments if requested
        if post_comments:
            click.echo("Posting review comments...")
            success = analyzer.post_review_comments(server_type, repo_owner, repo_name, pr_number, review)
            if success:
                click.echo("✅ Comments posted successfully")
            else:
                click.echo("❌ Failed to post comments")
        
        # Exit with appropriate code based on quality
        if review.metrics.overall_score < 6.0:
            click.echo(f"⚠️  Low quality score: {review.metrics.overall_score}/10")
            sys.exit(1)
        else:
            click.echo(f"✅ Analysis complete. Score: {review.metrics.overall_score}/10")
        
    except Exception as e:
        click.echo(f"Error: {e}")
        if ctx.obj['verbose']:
            import traceback
            traceback.print_exc()
        sys.exit(1)


@cli.command()
@click.argument('server_type', type=click.Choice(['github', 'gitlab', 'bitbucket']))
@click.pass_context
def test_connection(ctx, server_type: str):
    """Test connection to a git server."""
    
    try:
        # Load configuration
        config_loader = ConfigLoader(ctx.obj['config_path'])
        config = config_loader.load_config()
        
        # Initialize analyzer
        analyzer = PRAnalyzer(config.dict())
        
        # Test connection
        provider = analyzer.providers.get(server_type)
        if not provider:
            click.echo(f"❌ {server_type} provider is not configured")
            sys.exit(1)
        
        click.echo(f"Testing connection to {server_type}...")
        
        if provider.validate_connection():
            click.echo(f"✅ Connection to {server_type} successful")
        else:
            click.echo(f"❌ Connection to {server_type} failed")
            sys.exit(1)
    
    except Exception as e:
        click.echo(f"Error: {e}")
        if ctx.obj['verbose']:
            import traceback
            traceback.print_exc()
        sys.exit(1)


@cli.command()
@click.pass_context
def config_check(ctx):
    """Validate and display current configuration."""
    
    try:
        # Load configuration
        config_loader = ConfigLoader(ctx.obj['config_path'])
        config = config_loader.load_config()
        
        click.echo("Configuration Summary:")
        click.echo(f"  Config file: {ctx.obj['config_path']}")
        click.echo()
        
        # Show servers
        click.echo("Servers:")
        for name, server in config.servers.items():
            status = "✅ Enabled" if server.enabled else "❌ Disabled"
            token_status = "✅ Token found" if server.token else "❌ No token"
            click.echo(f"  {name}: {status}, {token_status}")
        
        click.echo()
        
        # Show AI configuration
        ai_config = config.review.ai
        ai_status = "✅ Enabled" if ai_config.get('enabled') else "❌ Disabled"
        click.echo(f"AI Suggestions: {ai_status}")
        if ai_config.get('enabled'):
            click.echo(f"  Provider: {ai_config.get('provider')}")
            click.echo(f"  Model: {ai_config.get('model')}")
        
        click.echo()
        
        # Validate configuration
        errors = config_loader.validate_config(config)
        if errors:
            click.echo("❌ Configuration Issues:")
            for error in errors:
                click.echo(f"  - {error}")
            sys.exit(1)
        else:
            click.echo("✅ Configuration is valid")
    
    except Exception as e:
        click.echo(f"Error: {e}")
        if ctx.obj['verbose']:
            import traceback
            traceback.print_exc()
        sys.exit(1)


@cli.command()
@click.option('--github-token', help='GitHub personal access token')
@click.option('--gitlab-token', help='GitLab personal access token')
@click.option('--bitbucket-token', help='Bitbucket app password')
@click.option('--openai-key', help='OpenAI API key')
@click.option('--anthropic-key', help='Anthropic API key')
@click.pass_context
def setup(ctx, github_token: Optional[str], gitlab_token: Optional[str], 
         bitbucket_token: Optional[str], openai_key: Optional[str], 
         anthropic_key: Optional[str]):
    """Interactive setup for PR Review Agent."""
    
    click.echo("🔧 PR Review Agent Setup")
    click.echo("=" * 30)
    
    # Load existing config or create new one
    config_loader = ConfigLoader(ctx.obj['config_path'])
    
    if os.path.exists(ctx.obj['config_path']):
        config = config_loader.load_config()
        click.echo(f"Found existing config at {ctx.obj['config_path']}")
    else:
        config = config_loader._create_config_object(config_loader._get_default_config())
        click.echo("Creating new configuration...")
    
    # Setup git servers
    click.echo("\n📡 Git Server Configuration")
    
    # GitHub
    if github_token or click.confirm("Configure GitHub integration?", default=True):
        token = github_token or click.prompt("GitHub Personal Access Token", hide_input=True)
        os.environ['GITHUB_TOKEN'] = token
        config.servers['github'].enabled = True
        click.echo("✅ GitHub configured")
    
    # GitLab
    if gitlab_token or click.confirm("Configure GitLab integration?", default=False):
        token = gitlab_token or click.prompt("GitLab Personal Access Token", hide_input=True)
        os.environ['GITLAB_TOKEN'] = token
        config.servers['gitlab'].enabled = True
        click.echo("✅ GitLab configured")
    
    # Bitbucket
    if bitbucket_token or click.confirm("Configure Bitbucket integration?", default=False):
        token = bitbucket_token or click.prompt("Bitbucket App Password", hide_input=True)
        os.environ['BITBUCKET_TOKEN'] = token
        config.servers['bitbucket'].enabled = True
        click.echo("✅ Bitbucket configured")
    
    # AI Configuration
    click.echo("\n🤖 AI Configuration")
    
    if openai_key or anthropic_key or click.confirm("Enable AI-powered suggestions?", default=False):
        config.review.ai['enabled'] = True
        
        if openai_key:
            os.environ['OPENAI_API_KEY'] = openai_key
            config.review.ai['provider'] = 'openai'
        elif anthropic_key:
            os.environ['ANTHROPIC_API_KEY'] = anthropic_key
            config.review.ai['provider'] = 'anthropic'
        else:
            provider = click.prompt("AI Provider", type=click.Choice(['openai', 'anthropic']), default='openai')
            config.review.ai['provider'] = provider
            
            if provider == 'openai':
                key = click.prompt("OpenAI API Key", hide_input=True)
                os.environ['OPENAI_API_KEY'] = key
            else:
                key = click.prompt("Anthropic API Key", hide_input=True)
                os.environ['ANTHROPIC_API_KEY'] = key
        
        click.echo("✅ AI suggestions enabled")
    
    # Save configuration
    config_loader.save_config(config)
    
    click.echo(f"\n✅ Setup complete! Configuration saved to {ctx.obj['config_path']}")
    click.echo("\nYou can now analyze PRs with:")
    click.echo("  pr-review analyze github owner/repo 123")


@cli.command()
@click.pass_context
def version(ctx):
    """Show version information."""
    from . import __version__, __author__, __description__
    
    click.echo(f"PR Review Agent v{__version__}")
    click.echo(f"Author: {__author__}")
    click.echo(f"Description: {__description__}")


if __name__ == '__main__':
    cli()
