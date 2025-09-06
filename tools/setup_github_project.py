#!/usr/bin/env python3
"""
GitHub Project Board Automation using GraphQL API
"""

import os
import sys
import json
import requests
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv('config/.env')
from typing import Optional, List, Dict, Any

class GitHubGraphQLClient:
    def __init__(self):
        self.token = os.getenv('GITHUB_TOKEN')
        self.url = 'https://api.github.com/graphql'
        self.headers = {
            'Authorization': f'bearer {self.token}',
            'Content-Type': 'application/json',
        }

    def execute(self, query: str, variables: Dict[str, Any] = None) -> Dict[str, Any]:
        """Execute a GraphQL query"""
        response = requests.post(
            self.url,
            headers=self.headers,
            json={'query': query, 'variables': variables or {}}
        )
        
        if response.status_code == 200:
            return response.json()
        else:
            print(f"Error: {response.status_code}")
            print(response.text)
            return None

class GitHubProjectSetup:
    def __init__(self):
        self.client = GitHubGraphQLClient()
        self.owner = os.getenv('GITHUB_OWNER')
        self.repo = os.getenv('GITHUB_REPO')
        self.project_number = int(os.getenv('GITHUB_PROJECT_NUMBER', '1'))

    def create_project(self) -> Optional[str]:
        """Create a new project using GraphQL API"""
        query = """
        mutation CreateProjectV2($input: CreateProjectV2Input!) {
          createProjectV2(input: $input) {
            projectV2 {
              id
              title
              url
            }
          }
        }
        """
        
        variables = {
            "input": {
                "ownerId": self.get_owner_id(),
                "title": os.getenv('GITHUB_PROJECT_NAME', 'AI Trading App'),
                "repositoryIds": [self.get_repository_id()]
            }
        }
        
        result = self.client.execute(query, variables)
        if result and 'data' in result:
            project = result['data']['createProjectV2']['projectV2']
            print(f"Created project: {project['title']}")
            print(f"URL: {project['url']}")
            return project['id']
        return None

    def setup_project_fields(self, project_id: str):
        """Setup custom fields for the project"""
        fields = [
            ("Status", "SINGLE_SELECT", ["Backlog", "To Do", "In Progress", "Review", "Done"]),
            ("Priority", "SINGLE_SELECT", ["High", "Medium", "Low"]),
            ("Type", "SINGLE_SELECT", ["Epic", "Story", "Task", "Bug"]),
            ("Story Points", "NUMBER", None)
        ]
        
        for name, type_, options in fields:
            self.create_project_field(project_id, name, type_, options)

    def create_project_field(self, project_id: str, name: str, type_: str, options: List[str] = None):
        """Create a custom field in the project"""
        query = """
        mutation CreateProjectField($input: CreateProjectV2FieldInput!) {
          createProjectV2Field(input: $input) {
            projectV2Field {
              id
              name
            }
          }
        }
        """
        
        variables = {
            "input": {
                "projectId": project_id,
                "dataType": type_,
                "name": name,
                "singleSelectOptions": [{"name": opt} for opt in (options or [])] if options else None
            }
        }
        
        result = self.client.execute(query, variables)
        if result and 'data' in result:
            print(f"Created field: {name}")

    def get_owner_id(self) -> Optional[str]:
        """Get GitHub owner ID"""
        query = """
        query($owner: String!) {
          user(login: $owner) {
            id
          }
          organization(login: $owner) {
            id
          }
        }
        """
        
        result = self.client.execute(query, {"owner": self.owner})
        if result and 'data' in result:
            return (result['data'].get('organization') or result['data'].get('user', {})).get('id')
        return None

    def create_repository(self) -> Optional[str]:
        """Create a new repository if it doesn't exist"""
        mutation = """
        mutation CreateRepository($input: CreateRepositoryInput!) {
          createRepository(input: $input) {
            repository {
              id
              name
              url
            }
          }
        }
        """
        
        variables = {
            "input": {
                "name": self.repo,
                "visibility": "PUBLIC",
                "description": "AI Trading System - A production-grade automated trading platform"
            }
        }
        
        result = self.client.execute(mutation, variables)
        if result and 'data' in result:
            repo = result['data']['createRepository']['repository']
            print(f"Created repository: {repo['name']}")
            print(f"URL: {repo['url']}")
            return repo['id']
        return None

    def get_repository_id(self) -> Optional[str]:
        """Get repository ID or create if it doesn't exist"""
        query = """
        query($owner: String!, $repo: String!) {
          repository(owner: $owner, name: $repo) {
            id
          }
        }
        """
        
        result = self.client.execute(query, {"owner": self.owner, "repo": self.repo})
        if result and 'data' in result and result['data']['repository']:
            return result['data']['repository']['id']
        
        # Repository doesn't exist, create it
        return self.create_repository()

def main():
    """Initialize GitHub Project"""
    setup = GitHubProjectSetup()
    
    print("Creating GitHub Project Board...")
    project_id = setup.create_project()
    
    if project_id:
        print("Setting up project fields...")
        setup.setup_project_fields(project_id)
        print("\n✓ Project setup completed successfully!")
        return True
    else:
        print("\n✗ Project setup failed!")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
