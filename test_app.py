#!/usr/bin/env python3
"""
Quick test script to verify the webhook application is working correctly
"""

import requests
import json
from datetime import datetime

BASE_URL = "http://localhost:5000"

def print_header(text):
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60)

def test_health():
    """Test health check endpoint"""
    print_header("Testing Health Check")
    try:
        response = requests.get(f"{BASE_URL}/api/health")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_push_webhook():
    """Test push webhook"""
    print_header("Testing Push Webhook")
    
    payload = {
        "ref": "refs/heads/staging",
        "pusher": {"name": "Travis"},
        "head_commit": {
            "id": "abc123def456",
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "message": "Update documentation"
        },
        "commits": []
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/webhook",
            json=payload,
            headers={"X-GitHub-Event": "push"}
        )
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 201
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_pull_request_webhook():
    """Test pull request webhook"""
    print_header("Testing Pull Request Webhook")
    
    payload = {
        "action": "opened",
        "pull_request": {
            "id": 12345,
            "user": {"login": "Travis"},
            "created_at": datetime.utcnow().isoformat() + "Z",
            "head": {"ref": "feature-branch"},
            "base": {"ref": "main"}
        }
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/webhook",
            json=payload,
            headers={"X-GitHub-Event": "pull_request"}
        )
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 201
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_get_events():
    """Test get events endpoint"""
    print_header("Testing Get Events Endpoint")
    try:
        response = requests.get(f"{BASE_URL}/api/events?limit=10")
        print(f"Status: {response.status_code}")
        data = response.json()
        print(f"Total Events: {data.get('count', 0)}")
        if data.get('events'):
            print(f"Latest Event:")
            event = data['events'][0]
            print(f"  Author: {event.get('author')}")
            print(f"  Action: {event.get('action')}")
            print(f"  Timestamp: {event.get('timestamp')}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_ui():
    """Test UI endpoint"""
    print_header("Testing UI Endpoint")
    try:
        response = requests.get(f"{BASE_URL}/")
        print(f"Status: {response.status_code}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    print("\n🧪 GitHub Webhook Application Test Suite")
    print("Make sure the application is running (python run.py)")
    
    results = []
    
    results.append(("Health Check", test_health()))
    results.append(("Push Webhook", test_push_webhook()))
    results.append(("Pull Request Webhook", test_pull_request_webhook()))
    results.append(("Get Events", test_get_events()))
    results.append(("UI Endpoint", test_ui()))
    
    print_header("Test Results Summary")
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{test_name:<30} {status}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n✨ All tests passed! Application is working correctly.")
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Please check the errors above.")
