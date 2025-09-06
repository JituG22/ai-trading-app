#!/usr/bin/env python3
"""
GitHub Project Board Automation
Handles project board creation, issue management, and status updates.
"""

import os
import sys
import requests
from typing import Optional, List, Dict, Any
from enum import Enum
from datetime import datetime

class IssueType(Enum):
    EPIC = "Epic"
    STORY = "Story"
    TASK = "Task"
    BUG = "Bug"

class IssueStatus(Enum):
    BACKLOG = "Backlog"
    TODO = "To Do"
    IN_PROGRESS = "In Progress"
    IN_REVIEW = "In Review"
    DONE = "Done"

class GitHubProjectAutomation:
    def __init__(self):
        self.token = os.getenv('GITHUB_TOKEN')
        self.owner = os.getenv('GITHUB_OWNER')
        self.repo = os.getenv('GITHUB_REPO')
        self.project_number = int(os.getenv('GITHUB_PROJECT_NUMBER', '1'))
        self.headers = {
            "Authorization": f"token {self.token}",
            "Accept": "application/vnd.github.v3+json",
            "Content-Type": "application/json"
        }
        self.api_url = "https://api.github.com"

    def create_project_board(self) -> bool:
        """Create a new project board with predefined columns"""
        url = f"{self.api_url}/orgs/{self.owner}/projects"
        
        data = {
            "name": os.getenv('GITHUB_PROJECT_NAME', 'AI Trading App'),
            "body": os.getenv('GITHUB_PROJECT_DESCRIPTION', 'AI Trading System Project Board')
        }
        
        response = requests.post(url, headers=self.headers, json=data)
        if response.status_code != 201:
            print(f"Failed to create project board: {response.text}")
            return False

        project_id = response.json()['id']
        
        # Create columns
        columns = [status.value for status in IssueStatus]
        for column in columns:
            self._create_column(project_id, column)
        
        return True

    def create_issue(self, title: str, body: str, issue_type: IssueType,
                    labels: List[str] = None, assignee: str = None) -> Optional[str]:
        """Create a new issue and add it to the project board"""
        url = f"{self.api_url}/repos/{self.owner}/{self.repo}/issues"
        
        if labels is None:
            labels = []
        labels.append(issue_type.value.lower())
        
        data = {
            "title": title,
            "body": body,
            "labels": labels,
            "assignee": assignee
        }
        
        response = requests.post(url, headers=self.headers, json=data)
        if response.status_code != 201:
            print(f"Failed to create issue: {response.text}")
            return None
            
        issue_number = response.json()['number']
        
        # Add to project board
        self._add_to_project(issue_number)
        
        return str(issue_number)

    def update_issue_status(self, issue_number: str, status: IssueStatus) -> bool:
        """Update the status of an issue in the project board"""
        project_id = self._get_project_id()
        if not project_id:
            return False
            
        card_id = self._get_card_id(issue_number)
        if not card_id:
            return False
            
        column_id = self._get_column_id(project_id, status.value)
        if not column_id:
            return False
            
        url = f"{self.api_url}/projects/columns/cards/{card_id}/moves"
        data = {
            "position": "bottom",
            "column_id": column_id
        }
        
        response = requests.post(url, headers=self.headers, json=data)
        return response.status_code == 201

    def create_epic(self, title: str, description: str, labels: List[str] = None) -> Optional[str]:
        """Create an epic (high-level grouping issue)"""
        return self.create_issue(title, description, IssueType.EPIC, labels)

    def create_story(self, title: str, description: str, epic_ref: str = None,
                    labels: List[str] = None) -> Optional[str]:
        """Create a user story"""
        if epic_ref:
            description = f"{description}\n\nPart of Epic #{epic_ref}"
        return self.create_issue(title, description, IssueType.STORY, labels)

    def create_task(self, title: str, description: str, story_ref: str = None,
                    labels: List[str] = None) -> Optional[str]:
        """Create a task"""
        if story_ref:
            description = f"{description}\n\nPart of Story #{story_ref}"
        return self.create_issue(title, description, IssueType.TASK, labels)

    def update_project_md(self, issue_number: str, status: str):
        """Update PROJECT.md with issue status changes"""
        # Implementation for updating PROJECT.md will be added
        pass

    # Private helper methods
    def _get_project_id(self) -> Optional[str]:
        """Get the project ID from project number"""
        url = f"{self.api_url}/orgs/{self.owner}/projects"
        response = requests.get(url, headers=self.headers)
        if response.status_code != 200:
            return None
            
        projects = response.json()
        for project in projects:
            if project['number'] == self.project_number:
                return str(project['id'])
        return None

    def _create_column(self, project_id: str, name: str) -> bool:
        """Create a column in the project board"""
        url = f"{self.api_url}/projects/{project_id}/columns"
        data = {"name": name}
        
        response = requests.post(url, headers=self.headers, json=data)
        return response.status_code == 201

    def _add_to_project(self, issue_number: int) -> bool:
        """Add an issue to the project board"""
        project_id = self._get_project_id()
        if not project_id:
            return False
            
        column_id = self._get_column_id(project_id, IssueStatus.BACKLOG.value)
        if not column_id:
            return False
            
        url = f"{self.api_url}/projects/columns/{column_id}/cards"
        data = {
            "content_id": issue_number,
            "content_type": "Issue"
        }
        
        response = requests.post(url, headers=self.headers, json=data)
        return response.status_code == 201

    def _get_column_id(self, project_id: str, column_name: str) -> Optional[str]:
        """Get column ID by name"""
        url = f"{self.api_url}/projects/{project_id}/columns"
        response = requests.get(url, headers=self.headers)
        if response.status_code != 200:
            return None
            
        columns = response.json()
        for column in columns:
            if column['name'] == column_name:
                return str(column['id'])
        return None

    def _get_card_id(self, issue_number: str) -> Optional[str]:
        """Get card ID for an issue"""
        project_id = self._get_project_id()
        if not project_id:
            return None
            
        url = f"{self.api_url}/projects/{project_id}/columns"
        response = requests.get(url, headers=self.headers)
        if response.status_code != 200:
            return None
            
        columns = response.json()
        for column in columns:
            cards_url = f"{self.api_url}/projects/columns/{column['id']}/cards"
            cards_response = requests.get(cards_url, headers=self.headers)
            if cards_response.status_code == 200:
                cards = cards_response.json()
                for card in cards:
                    if f"issues/{issue_number}" in card.get('content_url', ''):
                        return str(card['id'])
        return None

# Example usage
if __name__ == "__main__":
    automation = GitHubProjectAutomation()
    
    if len(sys.argv) < 2:
        print("Usage: github_project.py [create-board|create-epic|create-story|create-task|update-status]")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "create-board":
        success = automation.create_project_board()
        print(f"Project board creation: {'successful' if success else 'failed'}")
    
    elif command == "create-epic":
        if len(sys.argv) < 4:
            print("Usage: github_project.py create-epic <title> <description>")
            sys.exit(1)
        epic_id = automation.create_epic(sys.argv[2], sys.argv[3])
        if epic_id:
            print(f"Epic created with ID: {epic_id}")
    
    # Add more command-line handling as needed
