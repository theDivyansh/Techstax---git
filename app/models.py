from pymongo import MongoClient
from datetime import datetime
from bson import ObjectId
import os

# MongoDB Connection
MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017/')

# Lazy connection - only connect when needed
_client = None
_db = None
_events_collection = None

def get_events_collection():
    """Get the events collection, initializing connection if needed"""
    global _client, _db, _events_collection
    
    if _events_collection is None:
        try:
            _client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
            # Test connection
            _client.admin.command('ping')
            _db = _client['github_webhooks']
            _events_collection = _db['events']
        except Exception as e:
            print(f"Warning: MongoDB connection error: {e}")
            # Return None - will be handled in methods
            return None
    
    return _events_collection

class GithubEvent:
    """Model for storing GitHub webhook events"""
    
    @staticmethod
    def create(request_id, author, action, from_branch, to_branch, timestamp):
        """
        Create and store a new GitHub event in MongoDB
        
        Args:
            request_id: Git commit hash or PR ID
            author: GitHub username
            action: PUSH, PULL_REQUEST, or MERGE
            from_branch: Source branch
            to_branch: Destination branch
            timestamp: ISO format datetime string
        
        Returns:
            Inserted document ID
        """
        collection = get_events_collection()
        if collection is None:
            raise Exception("MongoDB connection failed")
        
        event = {
            'request_id': request_id,
            'author': author,
            'action': action,
            'from_branch': from_branch,
            'to_branch': to_branch,
            'timestamp': timestamp
        }
        result = collection.insert_one(event)
        return str(result.inserted_id)
    
    @staticmethod
    def get_all(limit=100):
        """Retrieve all events from MongoDB, sorted by timestamp descending"""
        collection = get_events_collection()
        if collection is None:
            # Return empty list if MongoDB is not available
            return []
        
        events = list(
            collection.find().sort('timestamp', -1).limit(limit)
        )
        # Convert ObjectId to string for JSON serialization
        for event in events:
            event['_id'] = str(event['_id'])
        return events
    
    @staticmethod
    def clear_all():
        """Clear all events (for testing purposes)"""
        collection = get_events_collection()
        if collection is None:
            return
        
        collection.delete_many({})
    
    @staticmethod
    def count():
        """Get total number of events"""
        collection = get_events_collection()
        if collection is None:
            return 0
        
        return collection.count_documents({})
