# GitHub Webhook Integration Application

This is a GitHub webhook integration application built with Flask and MongoDB that captures GitHub events (Push, Pull Request, Merge) and displays them in real-time.

## Features

- 🔗 **Webhook Integration**: Receives GitHub webhooks for Push, Pull Request, and Merge events
- 💾 **MongoDB Storage**: Persists webhook data with a structured schema
- 🔄 **Real-Time UI**: Polls MongoDB every 15 seconds to display latest events
- 🎨 **Clean Interface**: Minimal, modern UI displaying events in human-readable format
- 🚀 **Easy Deployment**: Docker-ready and easily deployable

## Tech Stack

- **Backend**: Python Flask
- **Database**: MongoDB
- **Frontend**: Vanilla JavaScript + CSS
- **Version Control**: Git
- **APIs**: GitHub Webhooks REST API

## Project Structure

```
github-webhook-app/
├── app/
│   ├── __init__.py          # Flask app initialization
│   ├── models.py            # MongoDB models
│   ├── routes.py            # Flask routes and endpoints
│   └── webhook_handler.py   # GitHub webhook parsing logic
├── templates/
│   └── index.html           # Main UI template
├── static/
│   ├── style.css            # UI styling
│   └── app.js               # Frontend polling and display logic
├── run.py                   # Application entry point
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

## Database Schema

Events are stored in MongoDB with the following schema:

```json
{
  "_id": ObjectID,
  "request_id": "commit_hash_or_pr_id",
  "author": "github_username",
  "action": "PUSH|PULL_REQUEST|MERGE",
  "from_branch": "source_branch",
  "to_branch": "destination_branch",
  "timestamp": "2021-04-01T21:30:00Z"
}
```

## Event Formats

### PUSH Event

**Format**: `{author} pushed to {to_branch} on {timestamp}`

**Example**: "Travis" pushed to "staging" on 1st April 2021 - 9:30 PM UTC

### PULL_REQUEST Event

**Format**: `{author} submitted a pull request from {from_branch} to {to_branch} on {timestamp}`

**Example**: "Travis" submitted a pull request from "staging" to "master" on 1st April 2021 - 9:00 AM UTC

### MERGE Event

**Format**: `{author} merged branch {from_branch} to {to_branch} on {timestamp}`

**Example**: "Travis" merged branch "dev" to "master" on 2nd April 2021 - 12:00 PM UTC

## Prerequisites

- Python 3.8+
- MongoDB 4.0+
- Git

## Installation

### 1. Clone the repository

```bash
git clone <repository-url>
cd github-webhook-app
```

### 2. Create a virtual environment

```bash
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the root directory:

```env
FLASK_ENV=development
FLASK_HOST=0.0.0.0
FLASK_PORT=5000
MONGO_URI=mongodb://localhost:27017/
WEBHOOK_SECRET=your_webhook_secret_here
```

### 5. Start MongoDB

Make sure MongoDB is running on your system:

```bash
# macOS (using Homebrew)
brew services start mongodb-community

# Windows (if installed as service)
mongod

# Or use Docker
docker run -d -p 27017:27017 mongo:latest
```

### 6. Run the application

```bash
python run.py
```

The application will be available at `http://localhost:5000`

## API Endpoints

### Webhook Endpoint

- **URL**: `POST /api/webhook`
- **Headers**:
  - `X-GitHub-Event`: Event type (push, pull_request)
  - `Content-Type`: application/json
- **Response**: JSON with status and stored event data

### Events Endpoint

- **URL**: `GET /api/events?limit=100`
- **Query Parameters**:
  - `limit` (optional): Maximum number of events to return (default: 100)
- **Response**: JSON array of stored events

### Health Check Endpoint

- **URL**: `GET /api/health`
- **Response**: Server health status

### Clear Events Endpoint (Development)

- **URL**: `DELETE /api/events`
- **Response**: Confirmation of deletion

## GitHub Webhook Setup

1. Go to your GitHub repository settings
2. Navigate to **Settings** → **Webhooks** → **Add webhook**
3. Configure:
   - **Payload URL**: `http://your-server:5000/api/webhook`
   - **Content type**: `application/json`
   - **Events**: Select "Push events" and "Pull request events"
   - **Active**: Check the box to activate
4. Click **Add webhook**

## Polling Mechanism

The frontend automatically polls the `/api/events` endpoint every 15 seconds using the `EventPoller` class in `app.js`. This ensures the UI always displays the latest events from MongoDB without requiring page refresh.

## Features Detailed

### Real-Time Display

- Events are fetched from MongoDB via REST API
- Automatic refresh every 15 seconds
- New events animate into view with slide-in effect
- Connection status indicator shows polling state

### Event Details

- Action type badge (PUSH, PULL_REQUEST, MERGE)
- Author name highlighted
- Branch names displayed as tags
- Full timestamp with date and time

### Responsive Design

- Works on desktop, tablet, and mobile
- Clean, minimal GitHub-inspired UI
- Dark theme for comfortable viewing
- Smooth animations and transitions

## Deployment

### Docker Deployment

1. Create a `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV FLASK_HOST=0.0.0.0
ENV FLASK_PORT=5000

EXPOSE 5000

CMD ["python", "run.py"]
```

2. Build and run:

```bash
docker build -t github-webhook-app .
docker run -p 5000:5000 -e MONGO_URI=mongodb://host.docker.internal:27017/ github-webhook-app
```

### Production Deployment

For production, use a production WSGI server:

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 run:app
```

## Troubleshooting

### MongoDB Connection Error

- Ensure MongoDB is running and accessible
- Check `MONGO_URI` environment variable
- Verify network connectivity if using remote MongoDB

### Webhook Not Received

- Check GitHub webhook settings and recent deliveries
- Verify firewall allows incoming requests
- Check application logs for parsing errors

### Events Not Displaying

- Open browser console (F12) for JavaScript errors
- Check API endpoint health: `http://localhost:5000/api/health`
- Verify MongoDB contains stored events

## Development

### Adding New Event Types

To add support for additional GitHub events:

1. Update `webhook_handler.py` with new parsing logic
2. Add corresponding event rendering in `app.js`
3. Update the webhook schema if needed

### Testing Webhooks Locally

Use ngrok to expose your local server:

```bash
ngrok http 5000
# Use the generated URL in GitHub webhook settings
```

Or test with curl:

```bash
curl -X POST http://localhost:5000/api/webhook \
  -H "X-GitHub-Event: push" \
  -H "Content-Type: application/json" \
  -d @test_payload.json
```

## License

MIT License - feel free to use this project for any purpose.

## Support

For issues, questions, or contributions, please open an issue in the repository.
