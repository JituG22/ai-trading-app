#!/usr/bin/env python3
"""
Initialize the AI Trading System project by setting up the GitHub Project Board
and creating initial epics for each phase.
"""

import os
import sys
from github_project import GitHubProjectAutomation

def create_initial_epics(automation):
    """Create epics for each major phase of the project"""
    epics = [
        {
            "title": "Phase 0: Foundation Setup",
            "description": "Setup project infrastructure, authentication, and governance.\n\n"
                         "Key Objectives:\n"
                         "- Setup GitHub repository and project board\n"
                         "- Configure authentication and security\n"
                         "- Establish development workflows"
        },
        {
            "title": "Phase 1: Core Infrastructure",
            "description": "Setup core infrastructure components.\n\n"
                         "Key Objectives:\n"
                         "- Database setup (TimescaleDB/ClickHouse)\n"
                         "- Redis cache configuration\n"
                         "- Basic backend and frontend structure"
        },
        {
            "title": "Phase 2: Core Trading Modules",
            "description": "Implement core trading functionality.\n\n"
                         "Key Objectives:\n"
                         "- Data layer implementation\n"
                         "- Risk management system\n"
                         "- Trading execution system\n"
                         "- Analysis framework"
        },
        {
            "title": "Phase 3: Advanced Features",
            "description": "Implement advanced trading features.\n\n"
                         "Key Objectives:\n"
                         "- AI/ML integration\n"
                         "- Real-time processing\n"
                         "- Advanced analytics"
        },
        {
            "title": "Phase 4: UI Implementation",
            "description": "Develop the user interface.\n\n"
                         "Key Objectives:\n"
                         "- Core trading components\n"
                         "- Advanced UI features\n"
                         "- Real-time data visualization"
        },
        {
            "title": "Phase 5: Testing & Validation",
            "description": "Comprehensive testing of all components.\n\n"
                         "Key Objectives:\n"
                         "- Unit testing\n"
                         "- Integration testing\n"
                         "- Performance testing\n"
                         "- Security testing"
        },
        {
            "title": "Phase 6: Documentation & Deployment",
            "description": "Finalize documentation and deployment setup.\n\n"
                         "Key Objectives:\n"
                         "- Complete documentation\n"
                         "- Production deployment configuration\n"
                         "- Monitoring setup"
        }
    ]
    
    epic_ids = []
    for epic in epics:
        epic_id = automation.create_epic(
            title=epic["title"],
            description=epic["description"],
            labels=["phase", "epic"]
        )
        if epic_id:
            print(f"Created epic: {epic['title']} (#{epic_id})")
            epic_ids.append(epic_id)
        else:
            print(f"Failed to create epic: {epic['title']}")
    
    return epic_ids

def main():
    """Initialize the project"""
    print("Initializing AI Trading System project...")
    
    automation = GitHubProjectAutomation()
    
    # Create project board
    print("\nCreating project board...")
    if automation.create_project_board():
        print("✓ Project board created successfully")
    else:
        print("✗ Failed to create project board")
        return False
    
    # Create initial epics
    print("\nCreating initial epics...")
    epic_ids = create_initial_epics(automation)
    
    if epic_ids:
        print(f"\n✓ Successfully created {len(epic_ids)} epics")
        print("\nProject initialization complete!")
        print("\nNext steps:")
        print("1. Review the project board at:")
        print(f"   https://github.com/users/{os.getenv('GITHUB_OWNER')}/projects/{os.getenv('GITHUB_PROJECT_NUMBER')}")
        print("2. Start working on Phase 0 tasks")
        print("3. Update PROJECT.md as you progress")
        return True
    else:
        print("\n✗ Failed to create epics")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
