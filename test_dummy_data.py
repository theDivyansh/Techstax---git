#!/usr/bin/env python3
"""
Test script to populate the application with dummy GitHub webhook data
"""

import requests
import json
from datetime import datetime, timedelta
import time

# API endpoints
WEBHOOK_URL = "http://localhost:5000/api/webhook"
EVENTS_URL = "http://localhost:5000/api/events"

# Dummy GitHub webhook payloads
def create_push_payload(author, branch, commit_hash):
    """Create a dummy GitHub push event payload"""
    return {
        "action": "opened",
        "pusher": {
            "name": author,
            "email": f"{author}@example.com"
        },
        "ref": f"refs/heads/{branch}",
        "before": "0000000000000000000000000000000000000000",
        "after": commit_hash,
        "repository": {
            "id": 123456,
            "name": "test-repo",
            "full_name": "testuser/test-repo",
            "private": False
        },
        "commits": [
            {
                "id": commit_hash,
                "message": "Test commit to main branch",
                "timestamp": datetime.now().isoformat(),
                "author": {
                    "name": author,
                    "email": f"{author}@example.com",
                    "username": author
                }
            }
        ],
        "timestamp": datetime.now().isoformat()
    }

def create_pull_request_payload(author, source_branch, target_branch, pr_number):
    """Create a dummy GitHub pull request event payload"""
    return {
        "action": "opened",
        "pull_request": {
            "id": pr_number,
            "number": pr_number,
            "state": "open",
            "title": f"Feature: {source_branch}",
            "user": {
                "login": author,
                "id": 12345
            },
            "head": {
                "ref": source_branch,
                "sha": f"abc{pr_number:03d}def1234567890abcdef1234567890"
            },
            "base": {
                "ref": target_branch,
                "sha": "xyz123abc456def7890abcdef1234567890xyz1"
            },
            "created_at": (datetime.now() - timedelta(hours=2)).isoformat(),
            "updated_at": datetime.now().isoformat()
        },
        "repository": {
            "id": 123456,
            "name": "test-repo",
            "full_name": "testuser/test-repo",
            "private": False
        },
        "sender": {
            "login": author,
            "id": 12345
        }
    }

def send_webhook(payload, event_type):
    """Send a webhook payload to the application"""
    headers = {
        "X-GitHub-Event": event_type,
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.post(WEBHOOK_URL, json=payload, headers=headers, timeout=5)
        return response.status_code, response.json()
    except Exception as e:
        return None, str(e)

def get_events():
    """Retrieve all events from the application"""
    try:
        response = requests.get(EVENTS_URL, timeout=5)
        return response.status_code, response.json()
    except Exception as e:
        return None, str(e)

def main():
    print("🚀 GitHub Webhook Application - Dummy Data Test")
    print("=" * 60)
    
    # Wait for Flask to be ready
    print("\n⏳ Waiting for Flask application to be ready...")
    max_retries = 10
    for i in range(max_retries):
        try:
            requests.get(f"http://localhost:5000/api/health", timeout=2)
            print("✅ Flask application is ready!")
            break
        except:
            if i < max_retries - 1:
                print(f"   Attempt {i+1}/{max_retries}... retrying in 1 second")
                time.sleep(1)
            else:
                print("❌ Flask application is not responding. Please start it with: python run.py")
                return
    
    # Test data
    test_data = [
        {
            "type": "push",
            "author": "alice",
            "branch": "main",
            "hash": "abc123def456abc123def456abc123def456abc1"
        },
        {
            "type": "push",
            "author": "bob",
            "branch": "feature/new-api",
            "hash": "def456abc123def456abc123def456abc123def4"
        },
        {
            "type": "pull_request",
            "author": "charlie",
            "source": "feature/auth",
            "target": "main",
            "pr": 42
        },
        {
            "type": "push",
            "author": "diana",
            "branch": "bugfix/database",
            "hash": "xyz789uvw012xyz789uvw012xyz789uvw012xyz7"
        },
        {
            "type": "pull_request",
            "author": "eve",
            "source": "refactor/models",
            "target": "develop",
            "pr": 43
        },
        {
            "type": "push",
            "author": "frank",
            "branch": "release/v2.0",
            "hash": "111222333444555666777888999000aaabbbcccd"
        }
    ]
    
    print("\n📤 Sending dummy webhook events...")
    print("-" * 60)
    
    success_count = 0
    for idx, data in enumerate(test_data, 1):
        try:
            if data["type"] == "push":
                payload = create_push_payload(data["author"], data["branch"], data["hash"])
                status, response = send_webhook(payload, "push")
                event_desc = f"PUSH by {data['author']} to {data['branch']}"
            else:  # pull_request
                payload = create_pull_request_payload(data["author"], data["source"], data["target"], data["pr"])
                status, response = send_webhook(payload, "pull_request")
                event_desc = f"PULL_REQUEST #{data['pr']} by {data['author']} ({data['source']} → {data['target']})"
            
            if status == 201:
                print(f"✅ Event {idx}: {event_desc}")
                success_count += 1
            elif status == 200:
                print(f"⚠️  Event {idx}: {event_desc} (Accepted but not stored)")
            else:
                print(f"❌ Event {idx}: {event_desc} - Status {status}")
                print(f"   Response: {response}")
        except Exception as e:
            print(f"❌ Event {idx}: Error - {e}")
    
    print("\n" + "=" * 60)
    print(f"📊 Results: {success_count}/{len(test_data)} events sent successfully")
    
    # Wait a moment and then retrieve events
    print("\n⏳ Waiting for events to be processed...")
    time.sleep(2)
    
    print("\n📥 Retrieving stored events...")
    print("-" * 60)
    
    status, response = get_events()
    if status == 200:
        events_data = response.get('events', [])
        event_count = response.get('count', 0)
        
        print(f"✅ Retrieved {event_count} events from the application\n")
        
        if event_count > 0:
            print("📋 Events in database:")
            for idx, event in enumerate(events_data, 1):
                action = event.get('action', 'UNKNOWN')
                author = event.get('author', 'unknown')
                timestamp = event.get('timestamp', 'N/A')
                to_branch = event.get('to_branch', 'N/A')
                
                print(f"\n   [{idx}] {action}")
                print(f"       Author: {author}")
                print(f"       To Branch: {to_branch}")
                print(f"       Timestamp: {timestamp}")
        else:
            print("⚠️  No events found in database. Verify MongoDB is running.")
    else:
        print(f"❌ Failed to retrieve events. Status: {status}")
        print(f"   Response: {response}")
    
    print("\n" + "=" * 60)
    print("✨ Test Complete!")
    print("\n🌐 Open the application in your browser:")
    print("   http://localhost:5000")
    print("\nYou should see the dummy events displayed on the dashboard.")
    print("=" * 60)

if __name__ == "__main__":
    main()
