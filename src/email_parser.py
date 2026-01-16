import base64
from datetime import datetime

def parse_gmail_message(msg):
    """Extract sender, subject, date, body from Gmail message."""
    try:
        # Get headers
        headers = msg['payload']['headers']
        header_dict = {h['name'].lower(): h['value'] for h in headers}
        
        # Sender
        sender = header_dict.get('from', 'Unknown')
        if '<' in sender and '>':
            sender = sender.split('<')[1].split('>')[0]
        
        # Subject
        subject = header_dict.get('subject', 'No Subject')
        
        # Date
        date = header_dict.get('date', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        
        # Body
        body = extract_body(msg['payload'])
        
        return {
            'sender': sender[:50],
            'subject': subject[:100],
            'date': date,
            'body': body[:500]
        }
    except Exception as e:
        print(f"Parse error: {e}")
        return None

def extract_body(payload):
    """Extract plain text body from Gmail payload."""
    try:
        # Check parts first
        if 'parts' in payload:
            for part in payload['parts']:
                if part['mimeType'] == 'text/plain':
                    if 'body' in part and 'data' in part['body']:
                        data = part['body']['data']
                        return base64.urlsafe_b64decode(data).decode('utf-8', errors='ignore')
        
        # Check payload body
        if 'body' in payload and 'data' in payload['body']:
            data = payload['body']['data']
            return base64.urlsafe_b64decode(data).decode('utf-8', errors='ignore')
        
        return "No body content"
    except:
        return "Could not parse body"

if __name__ == '__main__':
    print("✅ Email parser ready!")
