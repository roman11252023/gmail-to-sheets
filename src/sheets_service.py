import os.path
import pickle
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
import config

def get_sheets_service():
    """Authenticate and return Sheets service."""
    creds = None
    token_path = 'token_sheets.pickle'
    
    if os.path.exists(token_path):
        with open(token_path, 'rb') as token:
            creds = pickle.load(token)
    
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                'credentials/credentials.json', 
                config.SHEETS_SCOPE)
            creds = flow.run_local_server(port=0)
        
        with open(token_path, 'wb') as token:
            pickle.dump(creds, token)
    
    return build('sheets', 'v4', credentials=creds)

def append_to_sheet(service, row_data):
    """Append single row to Google Sheet."""
    try:
        body = {
            'values': [row_data]
        }
        service.spreadsheets().values().append(
            spreadsheetId=config.SHEET_ID,
            range=config.SHEET_NAME,
            valueInputOption='RAW',
            body=body
        ).execute()
        print(f"✅ Added to sheet: {row_data[1][:50]}...")
        return True
    except Exception as e:
        print(f"❌ Sheet error: {e}")
        return False

if __name__ == '__main__':
    service = get_sheets_service()
    print("✅ Sheets service connected!")
    print(f"SHEET_ID: {config.SHEET_ID}")
