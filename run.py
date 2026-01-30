"""
GitHub Webhook Integration Application
A Flask application that receives GitHub webhooks and displays events in real-time
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

from app import create_app

if __name__ == '__main__':
    app = create_app()
    
    # Get configuration from environment
    host = os.getenv('FLASK_HOST', '0.0.0.0')
    port = int(os.getenv('FLASK_PORT', 5000))
    debug = os.getenv('FLASK_ENV') == 'development'
    
    print(f"Starting GitHub Webhook Application")
    print(f"Server: {host}:{port}")
    print(f"Debug Mode: {debug}")
    print(f"MongoDB URI: {os.getenv('MONGO_URI', 'mongodb://localhost:27017/')}")
    print(f"\nWebhook Endpoint: http://localhost:{port}/api/webhook")
    print(f"UI Endpoint: http://localhost:{port}/")
    print(f"Health Check: http://localhost:{port}/api/health")
    
    app.run(host=host, port=port, debug=debug)
