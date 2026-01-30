from flask import Blueprint, request, jsonify, render_template, send_from_directory
from .webhook_handler import WebhookHandler
from .models import GithubEvent
import os

main_bp = Blueprint('main', __name__)
api_bp = Blueprint('api', __name__)

# Secret token for validating GitHub webhooks (optional, but recommended)
WEBHOOK_SECRET = os.getenv('WEBHOOK_SECRET', '')

@main_bp.route('/')
def index():
    """Render the main UI page"""
    return render_template('index.html')

@main_bp.route('/favicon.ico')
def favicon():
    """Handle favicon requests - return 204 No Content"""
    return '', 204

@api_bp.route('/webhook', methods=['POST'])
def webhook():
    """
    GitHub webhook endpoint
    
    GitHub sends webhook payloads to this endpoint with:
    - X-GitHub-Event header containing the event type
    - Signature header for validation (if secret is configured)
    """
    try:
        # Get the event type from GitHub headers
        event_type = request.headers.get('X-GitHub-Event', '')
        payload = request.get_json()
        
        if not payload:
            return jsonify({'error': 'Empty payload'}), 400
        
        print(f"Received webhook event: {event_type}")
        
        # Handle supported event types
        if event_type in ['push', 'pull_request']:
            event_data = WebhookHandler.handle_webhook(payload, event_type)
            
            if event_data:
                return jsonify({
                    'status': 'success',
                    'message': f'{event_data["action"]} event stored successfully',
                    'data': event_data
                }), 201
            else:
                return jsonify({
                    'status': 'error',
                    'message': 'Failed to parse webhook payload'
                }), 400
        else:
            return jsonify({
                'status': 'ignored',
                'message': f'Event type "{event_type}" is not supported'
            }), 200
    
    except Exception as e:
        print(f"Error processing webhook: {e}")
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@api_bp.route('/events', methods=['GET'])
def get_events():
    """
    Retrieve all stored events from MongoDB
    
    Query Parameters:
    - limit: Maximum number of events to return (default: 100)
    """
    try:
        limit = request.args.get('limit', 100, type=int)
        events = GithubEvent.get_all(limit=limit)
        
        return jsonify({
            'status': 'success',
            'count': len(events),
            'events': events
        }), 200
    
    except Exception as e:
        print(f"Error retrieving events: {e}")
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@api_bp.route('/events', methods=['DELETE'])
def delete_events():
    """Clear all events (for development/testing purposes)"""
    try:
        GithubEvent.clear_all()
        return jsonify({
            'status': 'success',
            'message': 'All events deleted'
        }), 200
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

@api_bp.route('/health', methods=['GET'])
def health():
    """Health check endpoint"""
    try:
        count = GithubEvent.count()
        return jsonify({
            'status': 'healthy',
            'event_count': count
        }), 200
    except Exception as e:
        return jsonify({
            'status': 'unhealthy',
            'error': str(e)
        }), 500
