"""
Example GitHub webhook payloads for testing

Use these with curl or a tool like Postman to test the webhook endpoint:

curl -X POST http://localhost:5000/api/webhook \
  -H "X-GitHub-Event: push" \
  -H "Content-Type: application/json" \
  -d @examples/push_payload.json
"""

# PUSH Event Example
push_payload = {
    "ref": "refs/heads/main",
    "before": "9049503576ace5874fa78313c0c3dc0ef8ce8499",
    "after": "0d1a26e67d8f5eaf1f6ba5c57fc3c7d91ac0fd1c",
    "repository": {
        "id": 12345678,
        "name": "test-repo",
        "full_name": "testuser/test-repo"
    },
    "pusher": {
        "name": "Travis",
        "email": "travis@example.com"
    },
    "head_commit": {
        "id": "0d1a26e67d8f5eaf1f6ba5c57fc3c7d91ac0fd1c",
        "timestamp": "2021-04-01T21:30:00Z",
        "message": "Update documentation",
        "author": {
            "name": "Travis",
            "email": "travis@example.com"
        }
    },
    "commits": [
        {
            "id": "0d1a26e67d8f5eaf1f6ba5c57fc3c7d91ac0fd1c",
            "timestamp": "2021-04-01T21:30:00Z",
            "message": "Update documentation"
        }
    ]
}

# PULL REQUEST Event Example
pull_request_payload = {
    "action": "opened",
    "number": 1,
    "pull_request": {
        "id": 1234567890,
        "title": "Add feature X",
        "user": {
            "login": "Travis"
        },
        "created_at": "2021-04-01T09:00:00Z",
        "head": {
            "ref": "staging",
            "sha": "abc123def456"
        },
        "base": {
            "ref": "master",
            "sha": "def456ghi789"
        }
    }
}

# MERGE Event Example (via Push with merge commit)
merge_payload = {
    "ref": "refs/heads/master",
    "repository": {
        "id": 12345678,
        "name": "test-repo"
    },
    "pusher": {
        "name": "Travis"
    },
    "head_commit": {
        "id": "merge123commit456",
        "timestamp": "2021-04-02T12:00:00Z",
        "message": "Merge pull request #1 from testuser/staging into master"
    },
    "commits": [
        {
            "id": "merge123commit456",
            "timestamp": "2021-04-02T12:00:00Z",
            "message": "Merge pull request #1 from testuser/staging into master"
        }
    ]
}

if __name__ == "__main__":
    import json
    print("Push Payload:")
    print(json.dumps(push_payload, indent=2))
    print("\n" + "="*50 + "\n")
    print("Pull Request Payload:")
    print(json.dumps(pull_request_payload, indent=2))
    print("\n" + "="*50 + "\n")
    print("Merge Payload:")
    print(json.dumps(merge_payload, indent=2))
