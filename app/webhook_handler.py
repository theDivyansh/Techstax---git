from datetime import datetime
from .models import GithubEvent
import json

class WebhookHandler:
    """Handle GitHub webhook payloads and extract relevant data"""
    
    @staticmethod
    def parse_push_event(payload):
        """
        Parse push event from GitHub webhook
        
        GitHub Webhook Push Event includes:
        - pusher.name or pusher.email
        - ref (branch reference like 'refs/heads/main')
        - head_commit.id (commit hash)
        - timestamp from head_commit
        """
        try:
            author = payload.get('pusher', {}).get('name', 'Unknown')
            to_branch = payload.get('ref', '').replace('refs/heads/', '')
            request_id = payload.get('head_commit', {}).get('id', '')
            
            # GitHub provides timestamp in the commit
            timestamp = payload.get('head_commit', {}).get('timestamp', datetime.utcnow().isoformat())
            if not isinstance(timestamp, str):
                timestamp = datetime.utcnow().isoformat() + 'Z'
            
            return {
                'request_id': request_id,
                'author': author,
                'action': 'PUSH',
                'from_branch': '',  # Not available in push event
                'to_branch': to_branch,
                'timestamp': timestamp
            }
        except Exception as e:
            print(f"Error parsing push event: {e}")
            return None
    
    @staticmethod
    def parse_pull_request_event(payload):
        """
        Parse pull request event from GitHub webhook
        
        GitHub Webhook PR Event includes:
        - pull_request.user.login (PR author)
        - pull_request.head.ref (source branch)
        - pull_request.base.ref (target branch)
        - pull_request.id (PR ID)
        - pull_request.created_at (timestamp)
        """
        try:
            pr = payload.get('pull_request', {})
            author = pr.get('user', {}).get('login', 'Unknown')
            from_branch = pr.get('head', {}).get('ref', '')
            to_branch = pr.get('base', {}).get('ref', '')
            request_id = str(pr.get('id', ''))
            timestamp = pr.get('created_at', datetime.utcnow().isoformat())
            
            return {
                'request_id': request_id,
                'author': author,
                'action': 'PULL_REQUEST',
                'from_branch': from_branch,
                'to_branch': to_branch,
                'timestamp': timestamp
            }
        except Exception as e:
            print(f"Error parsing pull request event: {e}")
            return None
    
    @staticmethod
    def parse_push_event_for_merge(payload):
        """
        Parse merge event from GitHub webhook
        
        A merge is detected when:
        - Push event has commits where the author is the merger
        - The action is detected as a merge commit
        - We can identify from the commit message or the merge commit itself
        """
        try:
            # Check if this is a merge commit by looking for merge-related information
            author = payload.get('pusher', {}).get('name', 'Unknown')
            to_branch = payload.get('ref', '').replace('refs/heads/', '')
            
            # For merge detection, we look at the commits in the push
            commits = payload.get('commits', [])
            if commits:
                # Check if any commit is a merge commit (has multiple parents)
                for commit in commits:
                    if 'Merge' in commit.get('message', ''):
                        request_id = commit.get('id', '')
                        timestamp = commit.get('timestamp', datetime.utcnow().isoformat())
                        
                        # Extract branch info from merge commit message if available
                        message = commit.get('message', '')
                        # Pattern: "Merge pull request #... from source/branch into target/branch"
                        from_branch = ''
                        if 'from' in message:
                            parts = message.split('from ')
                            if len(parts) > 1:
                                from_part = parts[1].split(' into ')[0].strip()
                                # Remove repository name if present (owner/repo format)
                                if '/' in from_part:
                                    from_branch = from_part.split('/')[-1]
                                else:
                                    from_branch = from_part
                        
                        return {
                            'request_id': request_id,
                            'author': author,
                            'action': 'MERGE',
                            'from_branch': from_branch,
                            'to_branch': to_branch,
                            'timestamp': timestamp
                        }
            
            return None
        except Exception as e:
            print(f"Error parsing merge event: {e}")
            return None
    
    @staticmethod
    def handle_webhook(request_json, event_type):
        """
        Main handler for incoming GitHub webhooks
        
        Args:
            request_json: JSON payload from GitHub webhook
            event_type: GitHub event type (push, pull_request, etc.)
        
        Returns:
            Stored event data or None if parsing failed
        """
        try:
            event_data = None
            
            if event_type == 'push':
                # First check if it's a merge
                event_data = WebhookHandler.parse_push_event_for_merge(request_json)
                
                # If not a merge, treat as regular push
                if not event_data:
                    event_data = WebhookHandler.parse_push_event(request_json)
            
            elif event_type == 'pull_request':
                event_data = WebhookHandler.parse_pull_request_event(request_json)
            
            # Store in MongoDB if successfully parsed
            if event_data:
                event_id = GithubEvent.create(
                    request_id=event_data['request_id'],
                    author=event_data['author'],
                    action=event_data['action'],
                    from_branch=event_data['from_branch'],
                    to_branch=event_data['to_branch'],
                    timestamp=event_data['timestamp']
                )
                event_data['_id'] = event_id
                return event_data
            
            return None
        except Exception as e:
            print(f"Error handling webhook: {e}")
            return None
