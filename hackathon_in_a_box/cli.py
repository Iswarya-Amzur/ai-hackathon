"""
Command-line interface for Hackathon in a Box.

This module provides a user-friendly CLI for orchestrating hackathon projects.
"""

import asyncio
import click
import json
import yaml
import logging
from pathlib import Path
from datetime import datetime
from typing import Optional, Dict, Any

from .config import Config, setup_logging, EXAMPLE_CONFIG_YAML, EXAMPLE_ENV_FILE
from .orchestrator import HackathonOrchestrator
from .models.state import ProjectPhase

logger = logging.getLogger(__name__)


@click.group()
@click.option('--config', '-c', type=click.Path(exists=True), help='Configuration file path')
@click.option('--verbose', '-v', is_flag=True, help='Enable verbose logging')
@click.pass_context
def cli(ctx, config, verbose):
    """Hackathon in a Box - AI-Powered Hackathon Project Generator."""
    
    # Ensure context object exists
    ctx.ensure_object(dict)
    
    # Load configuration
    if config:
        ctx.obj['config'] = Config.from_file(Path(config))
    else:
        ctx.obj['config'] = Config()
    
    # Override log level if verbose
    if verbose:
        ctx.obj['config'].log_level = 'DEBUG'
    
    # Setup logging
    setup_logging(ctx.obj['config'])
    
    click.echo("🚀 Hackathon in a Box - AI-Powered Project Generator")
    click.echo("=" * 50)


@cli.command()
@click.option('--idea', '-i', required=True, help='Project idea or description')
@click.option('--name', '-n', help='Project name (auto-generated if not provided)')
@click.option('--audience', '-a', help='Target audience description')
@click.option('--budget', '-b', type=int, help='Budget constraint (USD)')
@click.option('--timeline', '-t', help='Timeline constraint (e.g., "2 days", "1 week")')
@click.option('--tech-stack', help='Preferred technology stack')
@click.option('--output', '-o', type=click.Path(), help='Output directory')
@click.option('--dry-run', is_flag=True, help='Validate setup without executing')
@click.pass_context
def generate(ctx, idea, name, audience, budget, timeline, tech_stack, output, dry_run):
    """Generate a complete hackathon project from an idea."""
    
    config = ctx.obj['config']
    
    # Override output directory if specified
    if output:
        config.output_directory = Path(output)
        config.output_directory.mkdir(parents=True, exist_ok=True)
    
    # Build constraints dictionary
    constraints = {}
    if budget:
        constraints['budget'] = budget
    if timeline:
        constraints['timeline'] = timeline
    if tech_stack:
        constraints['technology_stack'] = tech_stack
    
    click.echo(f"💡 Project Idea: {idea}")
    if name:
        click.echo(f"📝 Project Name: {name}")
    if audience:
        click.echo(f"👥 Target Audience: {audience}")
    if constraints:
        click.echo(f"⚙️  Constraints: {constraints}")
    click.echo(f"📁 Output Directory: {config.output_directory}")
    click.echo()
    
    if dry_run:
        click.echo("🔍 Performing dry run validation...")
        asyncio.run(_validate_setup(config))
        return
    
    # Confirm execution
    if not click.confirm("🚀 Start hackathon project generation?"):
        click.echo("Operation cancelled.")
        return
    
    # Execute generation
    asyncio.run(_execute_generation(config, idea, name, audience, constraints))


@cli.command()
@click.pass_context
def status(ctx):
    """Check the status of the system and dependencies."""
    
    config = ctx.obj['config']
    
    click.echo("🔍 System Status Check")
    click.echo("-" * 30)
    
    asyncio.run(_check_status(config))


@cli.command()
@click.option('--format', '-f', type=click.Choice(['yaml', 'json']), default='yaml', help='Config file format')
@click.option('--output', '-o', type=click.Path(), help='Output file path')
def init(format, output):
    """Initialize a new configuration file."""
    
    if not output:
        output = f"hackathon_config.{format}"
    
    output_path = Path(output)
    
    if output_path.exists() and not click.confirm(f"File {output} already exists. Overwrite?"):
        click.echo("Operation cancelled.")
        return
    
    # Create example configuration
    config = Config()
    
    try:
        config.save_to_file(output_path)
        click.echo(f"✅ Configuration file created: {output}")
        click.echo()
        click.echo("📝 Next steps:")
        click.echo("1. Edit the configuration file with your settings")
        click.echo("2. Set up environment variables (see .env example)")
        click.echo("3. Run: hackathon-box status")
        
    except Exception as e:
        click.echo(f"❌ Failed to create configuration: {e}")


@cli.command()
@click.option('--type', '-t', type=click.Choice(['env', 'config']), default='env', help='Example type to show')
def example(type):
    """Show example configuration files."""
    
    if type == 'env':
        click.echo("📄 Example .env file:")
        click.echo("=" * 40)
        click.echo(EXAMPLE_ENV_FILE)
    else:
        click.echo("📄 Example config.yaml file:")
        click.echo("=" * 40)
        click.echo(EXAMPLE_CONFIG_YAML)


@cli.command()
@click.option('--agent', '-a', type=click.Choice(['researcher', 'product_manager', 'designer', 'developer', 'presenter', 'redteam']), help='Test specific agent')
@click.option('--idea', '-i', default="A simple task management app", help='Test idea')
@click.pass_context
def test(ctx, agent, idea):
    """Test individual agents or the complete system."""
    
    config = ctx.obj['config']
    
    click.echo(f"🧪 Testing system with idea: {idea}")
    click.echo("-" * 50)
    
    asyncio.run(_run_tests(config, agent, idea))


@cli.command()
@click.option('--project', '-p', type=click.Path(exists=True), required=True, help='Project directory')
@click.option('--format', '-f', type=click.Choice(['json', 'yaml', 'txt']), default='txt', help='Report format')
@click.option('--output', '-o', type=click.Path(), help='Output file path')
def report(project, format, output):
    """Generate a detailed report for an existing project."""
    
    project_path = Path(project)
    
    if not output:
        output = project_path / f"detailed_report.{format}"
    
    click.echo(f"📊 Generating report for: {project_path}")
    click.echo(f"📁 Output: {output}")
    
    try:
        _generate_detailed_report(project_path, Path(output), format)
        click.echo("✅ Report generated successfully")
    except Exception as e:
        click.echo(f"❌ Failed to generate report: {e}")


async def _validate_setup(config: Config):
    """Validate system setup."""
    
    click.echo("Checking configuration...")
    
    # Check LLM configuration
    if config.llm.api_key:
        click.echo("✅ LLM API key configured")
    else:
        click.echo("❌ LLM API key not configured")
    
    # Check integrations
    integrations = {
        "GitHub": config.is_integration_enabled("github"),
        "Jira": config.is_integration_enabled("jira"),
        "Slack": config.is_integration_enabled("slack")
    }
    
    for integration, enabled in integrations.items():
        status = "✅" if enabled else "⚠️ "
        click.echo(f"{status} {integration}: {'Enabled' if enabled else 'Disabled'}")
    
    # Check output directory
    if config.output_directory.exists():
        click.echo(f"✅ Output directory accessible: {config.output_directory}")
    else:
        click.echo(f"❌ Output directory not accessible: {config.output_directory}")
    
    # Test orchestrator initialization
    try:
        orchestrator = HackathonOrchestrator(config)
        status = await orchestrator.get_execution_status()
        
        if status["workflow_ready"]:
            click.echo("✅ Orchestrator initialized successfully")
        else:
            click.echo("❌ Orchestrator initialization failed")
        
        # Check agent status
        for agent in status["agents_available"]:
            click.echo(f"✅ {agent.title()} agent ready")
            
    except Exception as e:
        click.echo(f"❌ Orchestrator initialization failed: {e}")


async def _execute_generation(config: Config, idea: str, name: Optional[str], audience: Optional[str], constraints: Dict[str, Any]):
    """Execute the hackathon generation process."""
    
    try:
        # Initialize orchestrator
        click.echo("🔧 Initializing orchestrator...")
        orchestrator = HackathonOrchestrator(config)
        
        # Validate setup
        validation = await orchestrator.validate_dependencies()
        failed_checks = [k for k, v in validation.items() if not v]
        
        if failed_checks:
            click.echo(f"⚠️  Warning: Some dependencies failed validation: {failed_checks}")
            if not click.confirm("Continue anyway?"):
                return
        
        # Start generation with progress tracking
        start_time = datetime.now()
        
        with click.progressbar(length=6, label="Executing agents...") as bar:
            # This is a simplified progress bar - in a real implementation,
            # you'd want to track actual agent progress
            async def progress_callback(agent_name: str):
                click.echo(f"  ✅ {agent_name.title()} agent completed")
                bar.update(1)
            
            # Execute orchestration
            result = await orchestrator.orchestrate_hackathon(
                project_idea=idea,
                project_name=name,
                target_audience=audience,
                constraints=constraints
            )
        
        # Display results
        execution_time = (datetime.now() - start_time).total_seconds()
        
        click.echo()
        click.echo("🎉 Generation Complete!")
        click.echo("=" * 30)
        click.echo(f"📝 Project: {result.project_name}")
        click.echo(f"📁 Location: {result.project_directory}")
        click.echo(f"⏱️  Time: {execution_time:.1f}s")
        click.echo(f"📊 Success Rate: {result.success_metrics.get('success_rate', 0):.1%}")
        click.echo(f"📦 Deliverables: {len(result.final_deliverables)}")
        
        if result.errors:
            click.echo(f"⚠️  Errors: {len(result.errors)}")
        
        click.echo()
        click.echo("📋 Generated Deliverables:")
        for i, deliverable in enumerate(result.final_deliverables, 1):
            click.echo(f"  {i}. {deliverable}")
        
        # Show next steps
        click.echo()
        click.echo("🚀 Next Steps:")
        click.echo(f"  1. Review the project in: {result.project_directory}")
        click.echo("  2. Check the FINAL_REPORT.md for detailed information")
        click.echo("  3. Address any issues in the quality report")
        click.echo("  4. Use the presentation materials for your pitch")
        
    except Exception as e:
        click.echo(f"❌ Generation failed: {e}")
        logger.exception("Generation failed")


async def _check_status(config: Config):
    """Check detailed system status."""
    
    try:
        orchestrator = HackathonOrchestrator(config)
        status = await orchestrator.get_execution_status()
        validation = await orchestrator.validate_dependencies()
        
        # System status
        click.echo(f"🔧 System Ready: {'✅' if status['workflow_ready'] else '❌'}")
        click.echo(f"🧠 LLM Configured: {'✅' if status['config_valid'] else '❌'}")
        click.echo()
        
        # Agent status
        click.echo("🤖 Agent Status:")
        for agent in status["agents_available"]:
            ready = validation.get(f"{agent}_ready", False)
            click.echo(f"  {agent.title()}: {'✅' if ready else '❌'}")
        
        click.echo()
        
        # Integration status
        click.echo("🔗 Integration Status:")
        for integration, enabled in status["integrations"].items():
            click.echo(f"  {integration.title()}: {'✅' if enabled else '⚠️ '}")
        
        click.echo()
        
        # Configuration summary
        click.echo("⚙️  Configuration:")
        click.echo(f"  LLM Provider: {config.llm.provider}")
        click.echo(f"  LLM Model: {config.llm.model}")
        click.echo(f"  Output Directory: {config.output_directory}")
        click.echo(f"  Log Level: {config.log_level}")
        
    except Exception as e:
        click.echo(f"❌ Status check failed: {e}")


async def _run_tests(config: Config, agent_name: Optional[str], idea: str):
    """Run system tests."""
    
    try:
        from .models.state import HackathonState
        
        # Create test state
        test_state = HackathonState(
            project_idea=idea,
            project_name="Test Project",
            target_audience="Test users"
        )
        
        if agent_name:
            # Test specific agent
            click.echo(f"Testing {agent_name} agent...")
            orchestrator = HackathonOrchestrator(config)
            
            if agent_name in orchestrator.agents:
                agent = orchestrator.agents[agent_name]
                result = await agent.execute(test_state)
                
                if result.success:
                    click.echo(f"✅ {agent_name} agent test passed")
                    click.echo(f"   Execution time: {result.execution_time:.1f}s")
                    click.echo(f"   Deliverables: {len(result.deliverables)}")
                else:
                    click.echo(f"❌ {agent_name} agent test failed: {result.error}")
            else:
                click.echo(f"❌ Unknown agent: {agent_name}")
        else:
            # Test complete system
            click.echo("Testing complete system...")
            orchestrator = HackathonOrchestrator(config)
            
            # Quick validation test
            validation = await orchestrator.validate_dependencies()
            passed = sum(1 for v in validation.values() if v)
            total = len(validation)
            
            click.echo(f"System validation: {passed}/{total} checks passed")
            
            if passed == total:
                click.echo("✅ All tests passed")
            else:
                click.echo("⚠️  Some tests failed")
                for check, result in validation.items():
                    if not result:
                        click.echo(f"   ❌ {check}")
        
    except Exception as e:
        click.echo(f"❌ Test failed: {e}")


def _generate_detailed_report(project_path: Path, output_path: Path, format: str):
    """Generate a detailed report for an existing project."""
    
    # This would analyze the project directory and generate a comprehensive report
    # For now, just create a basic report
    
    report_data = {
        "project_path": str(project_path),
        "generated_at": datetime.now().isoformat(),
        "files_found": [],
        "analysis": "Basic report generation not yet implemented"
    }
    
    # Scan project directory
    if project_path.exists():
        for file_path in project_path.rglob("*"):
            if file_path.is_file():
                report_data["files_found"].append(str(file_path.relative_to(project_path)))
    
    # Save report
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        if format == 'json':
            json.dump(report_data, f, indent=2)
        elif format == 'yaml':
            yaml.safe_dump(report_data, f)
        else:  # txt
            f.write(f"Project Report: {project_path}\n")
            f.write(f"Generated: {report_data['generated_at']}\n\n")
            f.write(f"Files found: {len(report_data['files_found'])}\n")
            for file in report_data['files_found']:
                f.write(f"  - {file}\n")


if __name__ == "__main__":
    cli()
