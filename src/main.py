import json
from gmail_service import get_gmail_service
from sheets_service import get_sheets_service, append_to_sheet
from email_parser import parse_gmail_message

STATE_FILE = 'state.json'

def load_state():
    """Load last processed message ID."""
    try:
        with open(STATE_FILE, 'r') as f:
            return json.load(f)
    except:
        return {'last_id': None}

def save_state(last_id):
    """Save last processed message ID."""
    with open(STATE_FILE, 'w') as f:
        json.dump({'last_id': last_id}, f)

def main():
    print("🚀 Gmail → Sheets Bot Starting...")
    
    # Load services
    gmail = get_gmail_service()
    sheets = get_sheets_service()
    
    # Load state
    state = load_state()
    last_id = state.get('last_id')
    
    # Get unread emails
    results = gmail.users().messages().list(
        userId='me',
        q='is:unread',
        maxResults=10
    ).execute()
    
    messages = results.get('messages', [])
    print(f"📧 Found {len(messages)} unread emails")
    
    new_count = 0
    for msg in messages:
        msg_id = msg['id']
        if last_id and msg_id == last_id:
            print("✅ All caught up!")
            break
            
        # Get full message
        full_msg = gmail.users().messages().get(
            userId='me', 
            id=msg_id,
            format='full'
        ).execute()
        
        # Parse email
        parsed = parse_gmail_message(full_msg)
        if parsed:
            row = [
                parsed['date'],
                parsed['sender'],
                parsed['subject'],
                parsed['body']
            ]
            
            # Log to sheets
            if append_to_sheet(sheets, row):
                new_count += 1
        
        last_id = msg_id
    
    # Update state
    save_state(last_id)
    print(f"✅ Processed {new_count} new emails → state.json updated!")

if __name__ == '__main__':
    main()
