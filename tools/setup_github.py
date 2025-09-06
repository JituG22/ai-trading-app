#!/usr/bin/env python3
"""
GitHub Project Setup using REST API
"""

import os
import sys
import json
import requests
from typing import Optional, List, Dict, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv('config/.env')

class GitHubAPI:
    def __init__(self):
        self.token = os.getenv('GITHUB_TOKEN')
        self.owner = os.getenv('GITHUB_OWNER')
        self.repo = os.getenv('GITHUB_REPO')
        self.headers = {
            'Authorization': f'token {self.token}',
            'Accept': 'application/vnd.github.v2+json'
        }
        self.api_url = 'https://api.github.com'

    def create_repository(self) -> bool:
        """Create the repository if it doesn't exist"""
        url = f"{self.api_url}/user/repos"
        data = {
            "name": self.repo,
            "description": "AI Trading System - A production-grade automated trading platform",
            "private": False,
            "has_issues": True,
            "has_projects": True,
            "has_wiki": True,
            "auto_init": True
        }
        
        response = requests.post(url, headers=self.headers, json=data)
        if response.status_code in (201, 422):  # 422 means repo already exists
            print(f"Repository ready: https://github.com/{self.owner}/{self.repo}")
            return True
        else:
            print(f"Failed to create repository: {response.text}")
            return False

    def create_project(self) -> Optional[int]:
        """Create a new project board"""
        url = f"{self.api_url}/user/projects"
        data = {
            "name": os.getenv('GITHUB_PROJECT_NAME', 'AI Trading App'),
            "body": "AI Trading System Project Board"
        }
        
        response = requests.post(url, headers=self.headers, json=data)
        if response.status_code == 201:
            project = response.json()
            print(f"Created project: {project['name']}")
            print(f"URL: {project['html_url']}")
            return project['id']
        else:
            print(f"Failed to create project: {response.text}")
            return None

    def create_project_columns(self, project_id: int) -> bool:
        """Create the project columns"""
        columns = ["Backlog", "To Do", "In Progress", "Review", "Done"]
        url = f"{self.api_url}/projects/{project_id}/columns"
        
        for column in columns:
            data = {"name": column}
            response = requests.post(url, headers=self.headers, json=data)
            if response.status_code == 201:
                print(f"Created column: {column}")
            else:
                print(f"Failed to create column {column}: {response.text}")
                return False
        return True

    def setup_branch_protection(self) -> bool:
        """Setup branch protection rules"""
        url = f"{self.api_url}/repos/{self.owner}/{self.repo}/branches/main/protection"
        data = {
            "required_status_checks": {
                "strict": True,
                "contexts": ["tests"]
            },
            "enforce_admins": True,
            "required_pull_request_reviews": {
                "dismissal_restrictions": {},
                "dismiss_stale_reviews": True,
                "require_code_owner_reviews": True,
                "required_approving_review_count": 1
            },
            "restrictions": None
        }
        
        response = requests.put(url, headers=self.headers, json=data)
        if response.status_code in (200, 201):
            print("Branch protection rules set up")
            return True
        else:
            print(f"Failed to set up branch protection: {response.text}")
            return False

def main():
    """Set up GitHub repository and project board"""
    github = GitHubAPI()
    
    print("\nSetting up GitHub repository...")
    if not github.create_repository():
        return False
    
    print("\nCreating project board...")
    project_id = github.create_project()
    if not project_id:
        return False
    
    print("\nCreating project columns...")
    if not github.create_project_columns(project_id):
        return False
    
    print("\nSetting up branch protection...")
    if not github.setup_branch_protection():
        return False
    
    print("\n✓ GitHub setup completed successfully!")
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
