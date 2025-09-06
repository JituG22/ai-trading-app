#!/usr/bin/env python3
"""
GitHub Project V2 Setup using GraphQL API
"""

import os
import sys
import json
import requests
import time
from typing import Optional, List, Dict, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv('config/.env')

class GitHubAPI:
    def __init__(self):
        self.token = os.getenv('GITHUB_TOKEN')
        self.owner = os.getenv('GITHUB_OWNER')
        self.repo = os.getenv('GITHUB_REPO')
        self.rest_headers = {
            'Authorization': f'token {self.token}',
            'Accept': 'application/vnd.github.v2+json'
        }
        self.graphql_headers = {
            'Authorization': f'Bearer {self.token}',
            'Accept': 'application/vnd.github.v2+json'
        }
        self.rest_api_url = 'https://api.github.com'
        self.graphql_api_url = 'https://api.github.com/graphql'

    def create_repository(self) -> bool:
        """Create the repository if it doesn't exist"""
        url = f"{self.rest_api_url}/user/repos"
        data = {
            "name": self.repo,
            "description": "AI Trading System - A production-grade automated trading platform",
            "private": False,
            "has_issues": True,
            "has_projects": True,
            "has_wiki": True,
            "auto_init": True,
            "gitignore_template": "Python",
            "license_template": "mit"
        }
        
        response = requests.post(url, headers=self.rest_headers, json=data)
        if response.status_code in (201, 422):  # 422 means repo already exists
            print(f"Repository ready: https://github.com/{self.owner}/{self.repo}")
            return True
        else:
            print(f"Failed to create repository: {response.text}")
            return False

    def create_project_v2(self) -> Optional[str]:
        """Create a new project (V2) using GraphQL"""
        query = '''
        mutation ($input: CreateProjectV2Input!) {
          createProjectV2(input: $input) {
            projectV2 {
              id
              url
            }
          }
        }
        '''
        
        variables = {
            "input": {
                "ownerId": self.get_user_id(),
                "title": os.getenv('GITHUB_PROJECT_NAME', 'AI Trading App'),
                "repositoryId": self.get_repository_id()
            }
        }
        
        response = requests.post(
            self.graphql_api_url,
            headers=self.graphql_headers,
            json={"query": query, "variables": variables}
        )
        
        if response.status_code == 200:
            result = response.json()
            if "errors" in result:
                print(f"Failed to create project: {json.dumps(result['errors'], indent=2)}")
                return None
            project = result["data"]["createProjectV2"]["projectV2"]
            print(f"Created project: {project['url']}")
            return project["id"]
        else:
            print(f"Failed to create project: {response.text}")
            return None

    def get_user_id(self) -> str:
        """Get the authenticated user's node ID"""
        query = '''
        query {
          viewer {
            id
          }
        }
        '''
        
        response = requests.post(
            self.graphql_api_url,
            headers=self.graphql_headers,
            json={"query": query}
        )
        
        if response.status_code == 200:
            result = response.json()
            return result["data"]["viewer"]["id"]
        else:
            raise Exception(f"Failed to get user ID: {response.text}")

    def get_repository_id(self) -> str:
        """Get the repository's node ID"""
        query = '''
        query($owner: String!, $name: String!) {
          repository(owner: $owner, name: $name) {
            id
          }
        }
        '''
        
        variables = {
            "owner": self.owner,
            "name": self.repo
        }
        
        response = requests.post(
            self.graphql_api_url,
            headers=self.graphql_headers,
            json={"query": query, "variables": variables}
        )
        
        if response.status_code == 200:
            result = response.json()
            return result["data"]["repository"]["id"]
        else:
            raise Exception(f"Failed to get repository ID: {response.text}")

    def create_project_status_field(self, project_id: str) -> bool:
        """Create status field with options"""
        query = '''
        mutation ($input: CreateProjectV2FieldInput!) {
          createProjectV2Field(input: $input) {
            projectV2Field {
              ... on ProjectV2SingleSelectField {
                id
                name
                options {
                  id
                  name
                }
              }
            }
          }
        }
        '''
        
        variables = {
            "input": {
                "projectId": project_id,
                "dataType": "SINGLE_SELECT",
                "name": "Status",
                "singleSelectOptions": [
                    {"name": "Backlog", "color": "GRAY", "description": "Pending to be prioritized"},
                    {"name": "Todo", "color": "BLUE", "description": "Ready to be worked on"},
                    {"name": "In Progress", "color": "YELLOW", "description": "Currently being worked on"},
                    {"name": "Review", "color": "PURPLE", "description": "Ready for code review"},
                    {"name": "Done", "color": "GREEN", "description": "Completed and merged"}
                ]
            }
        }
        
        response = requests.post(
            self.graphql_api_url,
            headers=self.graphql_headers,
            json={"query": query, "variables": variables}
        )
        
        if response.status_code == 200 and "errors" not in response.json():
            print("Created Status field")
            return True
        else:
            print(f"Failed to create Status field: {response.text}")
            return False

    def create_project_priority_field(self, project_id: str) -> bool:
        """Create priority field with options"""
        query = '''
        mutation ($input: CreateProjectV2FieldInput!) {
          createProjectV2Field(input: $input) {
            projectV2Field {
              ... on ProjectV2SingleSelectField {
                id
                name
                options {
                  id
                  name
                }
              }
            }
          }
        }
        '''
        
        variables = {
            "input": {
                "projectId": project_id,
                "dataType": "SINGLE_SELECT",
                "name": "Priority",
                "singleSelectOptions": [
                    {"name": "High", "color": "RED", "description": "Critical priority task"},
                    {"name": "Medium", "color": "YELLOW", "description": "Normal priority task"},
                    {"name": "Low", "color": "GREEN", "description": "Low priority task"}
                ]
            }
        }
        
        response = requests.post(
            self.graphql_api_url,
            headers=self.graphql_headers,
            json={"query": query, "variables": variables}
        )
        
        if response.status_code == 200 and "errors" not in response.json():
            print("Created Priority field")
            return True
        else:
            print(f"Failed to create Priority field: {response.text}")
            return False

    def create_project_text_field(self, project_id: str, field_name: str) -> bool:
        """Create a text field"""
        query = '''
        mutation ($input: CreateProjectV2FieldInput!) {
          createProjectV2Field(input: $input) {
            projectV2Field {
              ... on ProjectV2Field {
                id
                name
              }
            }
          }
        }
        '''
        
        variables = {
            "input": {
                "projectId": project_id,
                "dataType": "TEXT",
                "name": field_name
            }
        }
        
        response = requests.post(
            self.graphql_api_url,
            headers=self.graphql_headers,
            json={"query": query, "variables": variables}
        )
        
        if response.status_code == 200 and "errors" not in response.json():
            print(f"Created {field_name} field")
            return True
        else:
            print(f"Failed to create {field_name} field: {response.text}")
            return False

    def create_project_number_field(self, project_id: str, field_name: str) -> bool:
        """Create a number field"""
        query = '''
        mutation ($input: CreateProjectV2FieldInput!) {
          createProjectV2Field(input: $input) {
            projectV2Field {
              ... on ProjectV2Field {
                id
                name
              }
            }
          }
        }
        '''
        
        variables = {
            "input": {
                "projectId": project_id,
                "dataType": "NUMBER",
                "name": field_name
            }
        }
        
        response = requests.post(
            self.graphql_api_url,
            headers=self.graphql_headers,
            json={"query": query, "variables": variables}
        )
        
        if response.status_code == 200 and "errors" not in response.json():
            print(f"Created {field_name} field")
            return True
        else:
            print(f"Failed to create {field_name} field: {response.text}")
            return False

    def setup_branch_protection(self) -> bool:
        """Setup branch protection rules"""
        url = f"{self.rest_api_url}/repos/{self.owner}/{self.repo}/branches/main/protection"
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
        
        response = requests.put(url, headers=self.rest_headers, json=data)
        if response.status_code in (200, 201):
            print("Branch protection rules set up")
            return True
        else:
            print(f"Failed to set up branch protection: {response.text}")
            return False

def main():
    """Set up repository and branch protection rules"""
    github = GitHubAPI()
    
    print("\nRecreating repository with proper initialization...")
    if not github.create_repository():
        return False
    
    # Wait for repository to be fully initialized
    print("\nWaiting for repository to be fully initialized...")
    time.sleep(20)  # Give it more time to initialize
    
    print("\nSetting up branch protection...")
    if not github.setup_branch_protection():
        return False
    
    print("\n✓ Setup completed successfully!")
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
