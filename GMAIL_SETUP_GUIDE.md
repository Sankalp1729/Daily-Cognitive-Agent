# Gmail API Setup Guide for SmartBrief v3

This guide will help you set up Gmail API integration to fetch real emails for SmartBrief v3.

## Prerequisites

- Google account with Gmail
- Python 3.7+ installed
- Basic knowledge of Google Cloud Console

## Step 1: Create a Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click "Select a project" → "New Project"
3. Enter a project name (e.g., "SmartBrief v3")
4. Click "Create"

## Step 2: Enable Gmail API

1. In your Google Cloud project, go to "APIs & Services" → "Library"
2. Search for "Gmail API"
3. Click on "Gmail API" → "Enable"

## Step 3: Create OAuth 2.0 Credentials

1. Go to "APIs & Services" → "Credentials"
2. Click "Create Credentials" → "OAuth client ID"
3. If prompted, configure the OAuth consent screen:
   - User Type: External
   - App name: SmartBrief v3
   - User support email: your email
   - Developer contact information: your email
   - Save and continue through all steps

4. Create OAuth 2.0 Client ID:
   - Application type: Desktop application
   - Name: SmartBrief v3 Desktop Client
   - Click "Create"

5. Download the credentials file (JSON format)
6. Rename it to `credentials.json` and place it in your project root

## Step 4: Install Required Dependencies

```bash
pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client
```

## Step 5: Generate Access Token

Create a script to generate your access token:

```python
# generate_token.py
import os
import pickle
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request

# Gmail API scopes
SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/gmail.modify'
]

def generate_token():
    creds = None
    
    # Load existing token
    if os.path.exists('token.pickle'):
        with open('token.pickle', 'rb') as token:
            creds = pickle.load(token)
    
    # If no valid credentials, get new ones
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                'credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        
        # Save credentials
        with open('token.pickle', 'wb') as token:
            pickle.dump(creds, token)
    
    print("Token generated successfully!")
    print(f"Access token: {creds.token}")
    print(f"Refresh token: {creds.refresh_token}")

if __name__ == '__main__':
    generate_token()
```

Run the script:
```bash
python generate_token.py
```

## Step 6: Configure Environment Variables

1. Copy `env_configuration.txt` to `.env`
2. Update the following variables with your actual values:

```env
# Gmail API credentials
GMAIL_CLIENT_ID=your_client_id_from_credentials.json
GMAIL_CLIENT_SECRET=your_client_secret_from_credentials.json
GMAIL_REFRESH_TOKEN=your_refresh_token_from_generate_token.py

# Email settings
EMAIL_FETCH_LIMIT=50
EMAIL_FETCH_INTERVAL=300
EMAIL_LABELS=INBOX,IMPORTANT,UNREAD
EMAIL_EXCLUDE_LABELS=SPAM,TRASH
```

## Step 7: Update Email Fetcher

Update your `email_fetcher.py` to use the Gmail API:

```python
# email_fetcher.py
import os
import base64
import pickle
from datetime import datetime
from typing import List, Dict, Any
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

class GmailFetcher:
    def __init__(self):
        self.SCOPES = [
            'https://www.googleapis.com/auth/gmail.readonly',
            'https://www.googleapis.com/auth/gmail.modify'
        ]
        self.service = self._authenticate()
    
    def _authenticate(self):
        creds = None
        
        # Load existing token
        if os.path.exists('token.pickle'):
            with open('token.pickle', 'rb') as token:
                creds = pickle.load(token)
        
        # If no valid credentials, get new ones
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(
                    'credentials.json', self.SCOPES)
                creds = flow.run_local_server(port=0)
            
            # Save credentials
            with open('token.pickle', 'wb') as token:
                pickle.dump(creds, token)
        
        return build('gmail', 'v1', credentials=creds)
    
    def fetch_emails(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Fetch emails from Gmail"""
        try:
            # Get email messages
            results = self.service.users().messages().list(
                userId='me',
                labelIds=['INBOX'],
                maxResults=limit
            ).execute()
            
            messages = results.get('messages', [])
            emails = []
            
            for message in messages:
                msg = self.service.users().messages().get(
                    userId='me', 
                    id=message['id'],
                    format='full'
                ).execute()
                
                # Extract email data
                headers = msg['payload']['headers']
                subject = next((h['value'] for h in headers if h['name'] == 'Subject'), 'No Subject')
                sender = next((h['value'] for h in headers if h['name'] == 'From'), 'Unknown')
                date = next((h['value'] for h in headers if h['name'] == 'Date'), '')
                
                # Extract body
                body = self._extract_body(msg['payload'])
                
                email_data = {
                    'id': message['id'],
                    'subject': subject,
                    'sender': sender,
                    'date': date,
                    'body': body,
                    'platform': 'email',
                    'user_id': 'gmail_user',
                    'message_text': f"Subject: {subject}\nFrom: {sender}\n\n{body}",
                    'timestamp': date,
                    'summary': f"Email from {sender}: {subject}",
                    'type': 'email'
                }
                
                emails.append(email_data)
            
            return emails
            
        except HttpError as error:
            print(f'An error occurred: {error}')
            return []
    
    def _extract_body(self, payload):
        """Extract email body from payload"""
        if 'parts' in payload:
            for part in payload['parts']:
                if part['mimeType'] == 'text/plain':
                    data = part['body']['data']
                    return base64.urlsafe_b64decode(data).decode('utf-8')
        
        if 'body' in payload and 'data' in payload['body']:
            data = payload['body']['data']
            return base64.urlsafe_b64decode(data).decode('utf-8')
        
        return "No body content"

# Usage example
if __name__ == "__main__":
    fetcher = GmailFetcher()
    emails = fetcher.fetch_emails(10)
    
    for email in emails:
        print(f"Subject: {email['subject']}")
        print(f"From: {email['sender']}")
        print(f"Body: {email['body'][:100]}...")
        print("-" * 50)
```

## Step 8: Test Email Fetching

Run the test script to verify everything works:

```bash
python test_smartbrief_v3.py
```

## Step 9: Integration with SmartBrief v3

Update your main application to use real email fetching:

```python
# In your main app.py or wherever you want to fetch emails
from email_fetcher import GmailFetcher
from smart_summarizer_v3 import SmartSummarizerV3
from flow_handler import FlowHandler

def fetch_and_process_emails():
    # Initialize components
    gmail_fetcher = GmailFetcher()
    summarizer = SmartSummarizerV3()
    flow_handler = FlowHandler("email_data")
    
    # Fetch emails
    emails = gmail_fetcher.fetch_emails(limit=20)
    
    # Process each email
    for email in emails:
        # Analyze with SmartBrief v3
        analysis = summarizer.summarize(email, use_context=True)
        
        # Process through ContextFlow
        result = flow_handler.process_platform_summary(email)
        
        print(f"Processed email: {email['subject']}")
        print(f"Analysis: {analysis['summary']}")
        print(f"Task created: {result['success']}")
        print("-" * 50)

# Run email processing
if __name__ == "__main__":
    fetch_and_process_emails()
```

## Troubleshooting

### Common Issues:

1. **"Invalid credentials" error**
   - Make sure your `credentials.json` file is in the project root
   - Regenerate the token using `generate_token.py`

2. **"Quota exceeded" error**
   - Gmail API has daily quotas
   - Implement rate limiting in your application

3. **"Permission denied" error**
   - Make sure you've enabled Gmail API in Google Cloud Console
   - Check that your OAuth consent screen is configured correctly

4. **Token expiration**
   - The refresh token will automatically handle token renewal
   - If issues persist, delete `token.pickle` and regenerate

### Security Best Practices:

1. **Never commit credentials to version control**
   - Add `credentials.json`, `token.pickle`, and `.env` to `.gitignore`

2. **Use environment variables**
   - Store sensitive data in `.env` file
   - Use `python-dotenv` to load environment variables

3. **Implement proper error handling**
   - Handle API rate limits
   - Implement retry logic for failed requests

4. **Monitor API usage**
   - Check Google Cloud Console for API usage metrics
   - Set up alerts for quota limits

## Advanced Configuration

### Custom Email Filters

You can customize which emails to fetch:

```python
# Fetch emails with specific labels
results = self.service.users().messages().list(
    userId='me',
    labelIds=['INBOX', 'IMPORTANT'],
    q='is:unread',  # Only unread emails
    maxResults=limit
).execute()
```

### Real-time Email Monitoring

For real-time email processing, implement a webhook or polling mechanism:

```python
import time
import threading

def monitor_emails():
    while True:
        emails = gmail_fetcher.fetch_emails(limit=10)
        for email in emails:
            # Process new emails
            process_email(email)
        time.sleep(300)  # Check every 5 minutes

# Start monitoring in background
thread = threading.Thread(target=monitor_emails, daemon=True)
thread.start()
```

This setup will enable SmartBrief v3 to fetch and process real emails from Gmail, providing comprehensive email analysis and task management capabilities.
