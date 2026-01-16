import os.path
import pickle
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# FIX: Add parent directory to Python path
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

def get_gmail_service():
    """Authenticate and return Gmail service."""
    creds = None
    
    # Token file stores access/refresh tokens
    token_path = 'token_gmail.pickle'
    
    if os.path.exists(token_path):
        with open(token_path, 'rb') as token:
            creds = pickle.load(token)
    
    # If no valid creds, request authorization
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                'credentials/credentials.json', 
                config.GMAIL_SCOPE)
            creds = flow.run_local_server(port=0)
        
        # Save credentials for next run
        with open(token_path, 'wb') as token:
            pickle.dump(creds, token)
    
    return build('gmail', 'v1', credentials=creds)

def get_unread_emails(service, max_results=10):
    """Fetch unread emails from Inbox."""
    try:
        # List unread emails
        results = service.users().messages().list(
            userId='me',
            q='is:unread in:inbox',
            maxResults=max_results
        ).execute()
        
        messages = results.get('messages', [])
        emails = []
        
        for msg in messages:
            email_data = service.users().messages().get(
                userId='me', 
                id=msg['id'],
                format='full'
            ).execute()
            emails.append(email_data)
        
        return emails
    except Exception as e:
        print(f"Error fetching emails: {e}")
        return []

if __name__ == '__main__':
    service = get_gmail_service()
    print("✅ Gmail service connected!")
    emails = get_unread_emails(service, 5)
    print(f"Found {len(emails)} unread emails")
