"""
Main entry point for Hackathon in a Box CLI.
"""

import argparse
import os
import sys
import logging
from dotenv import load_dotenv

from .state import HackathonState
from .graph import build_graph

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def parse_args():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Hackathon in a Box - AI-powered hackathon project generator"
    )
    parser.add_argument(
        "--challenge",
        required=True,
        help="The hackathon challenge description"
    )
    return parser.parse_args()


def print_summary(final_state):
    """Print a summary of generated deliverables."""
    print("\n" + "="*60)
    print("🎉 HACKATHON PROJECT SUMMARY")
    print("="*60)
    
    # Handle both dict and HackathonState object
    if isinstance(final_state, dict):
        challenge = final_state.get('challenge', 'Unknown')
        iteration = final_state.get('iteration', 0)
        approved = final_state.get('human_approval', False) or final_state.get('all_approved', False)
        repo_url = final_state.get('repo_url')
        code_paths = final_state.get('code_paths', [])
        spec_path = final_state.get('spec_path')
        pitch_path = final_state.get('pitch_path')
        wireframe_path = final_state.get('wireframe_path')
    else:
        challenge = final_state.challenge
        iteration = final_state.iteration
        approved = final_state.approved()
        repo_url = final_state.repo_url
        code_paths = final_state.code_paths
        spec_path = final_state.spec_path
        pitch_path = final_state.pitch_path
        wireframe_path = final_state.wireframe_path
    
    print(f"📝 Challenge: {challenge}")
    print(f"🔄 Iterations: {iteration}")
    print(f"✅ Approved: {'Yes' if approved else 'No'}")
    
    print("\n📦 DELIVERABLES:")
    
    # Repository
    if repo_url:
        print(f"  🔗 Repository: {repo_url}")
        if code_paths:
            print(f"     Files: {len(code_paths)} code files")
    else:
        print("  ❌ Repository: Not created")
    
    # Design assets
    design_assets = final_state.get('design_assets', []) if isinstance(final_state, dict) else final_state.design_assets
    if design_assets:
        print(f"  🎨 Design: {len(design_assets)} assets")
        for asset in design_assets:
            print(f"     - {asset}")
    else:
        print("  ❌ Design: No assets created")
    
    # Documentation
    spec_md_path = final_state.get('spec_md_path') if isinstance(final_state, dict) else final_state.spec_md_path
    if spec_md_path:
        print(f"  📋 Specification: {spec_md_path}")
    else:
        print("  ❌ Specification: Not created")
    
    slides_path = final_state.get('slides_path') if isinstance(final_state, dict) else final_state.slides_path
    if slides_path:
        print(f"  📊 Presentation: {slides_path}")
    else:
        print("  ❌ Presentation: Not created")
    
    # Project management
    jira_epic_url = final_state.get('jira_epic_url') if isinstance(final_state, dict) else final_state.jira_epic_url
    if jira_epic_url:
        print(f"  📋 Jira Epic: {jira_epic_url}")
        jira_tasks = final_state.get('jira_tasks', []) if isinstance(final_state, dict) else final_state.jira_tasks
        if jira_tasks:
            print(f"     Tasks: {len(jira_tasks)} items")
    else:
        print("  ⚠️  Jira: Not configured or failed")
    
    # Feedback
    feedback = final_state.get('feedback', []) if isinstance(final_state, dict) else final_state.feedback
    if feedback:
        print(f"\n💬 FEEDBACK ({len(feedback)} reviews):")
        for i, feedback_item in enumerate(feedback, 1):
            # Show first 100 chars of each feedback
            preview = feedback_item[:100] + "..." if len(feedback_item) > 100 else feedback_item
            print(f"  {i}. {preview}")
    
    # Approvals
    print(f"\n✅ APPROVALS:")
    approvals = final_state.get('approvals', {}) if isinstance(final_state, dict) else final_state.approvals
    for role, approved_status in approvals.items():
        status = "✅" if approved_status else "❌"
        print(f"  {status} {role.title()}: {'Approved' if approved_status else 'Pending'}")
    
    print("\n" + "="*60)
    
    if approved:
        print("🎊 PROJECT READY FOR PRESENTATION!")
    else:
        print("⚠️  Project needs additional work before presentation")
    
    print("="*60)


def main():
    """Main application entry point."""
    try:
        # Load environment variables
        load_dotenv()
        
        # Parse command line arguments
        args = parse_args()
        
        # Validate required environment variables
        if not os.getenv("OPENAI_API_KEY"):
            logger.error("OPENAI_API_KEY environment variable is required")
            print("❌ Error: OPENAI_API_KEY not found in environment")
            print("Please set your OpenAI API key in .env file")
            return 1
        
        # Create initial state
        logger.info(f"Starting hackathon generation for: {args.challenge[:50]}...")
        initial_state = HackathonState(challenge=args.challenge)
        
        # Build and execute workflow
        logger.info("Building workflow graph...")
        graph = build_graph()
        
        logger.info("Executing workflow...")
        print(f"🚀 Starting hackathon project generation...")
        print(f"📝 Challenge: {args.challenge}")
        print("⏳ This may take a few minutes...\n")
        
        # Run the workflow
        final_state = graph.invoke(initial_state)
        
        # Print summary of results
        print_summary(final_state)
        
        # Determine exit code  
        if isinstance(final_state, dict):
            approved = final_state.get('human_approval', False) or final_state.get('all_approved', False)
        else:
            approved = final_state.approved()
            
        if approved:
            logger.info("Workflow completed successfully with approval")
            return 0
        else:
            logger.warning("Workflow completed but project not fully approved")
            return 0  # Still successful execution, just needs more work
            
    except KeyboardInterrupt:
        logger.info("Workflow interrupted by user")
        print("\n⚠️  Workflow interrupted by user")
        return 130  # Standard exit code for Ctrl+C
        
    except Exception as e:
        logger.error(f"Unexpected error: {e}", exc_info=True)
        print(f"\n❌ Unexpected error: {e}")
        print("Check logs for detailed error information")
        return 1


if __name__ == "__main__":
    sys.exit(main())
