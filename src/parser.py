import re
from pathlib import Path
from typing import List, Dict

def parse_whatsapp_chat(filepath: str, chat_name: str = "") -> List[Dict]:
    """
    Parses a WhatsApp chat export .txt file and extracts metadata for image attachments.
    Handles the common Android format: 'DD/MM/YY, HH:MM - Sender: filename.jpg (file attached)'
    or similar variations.
    """
    metadata_list = []
    
    # Regex to capture Date, Time, Sender, and Message
    # Example format: 12/04/2023, 10:30 am - John Doe: IMG-20230412-WA0001.jpg (file attached)
    # Also handles 24h format: 12/04/2023, 10:30 - John Doe: ...
    pattern = re.compile(r'^(\d{1,2}/\d{1,2}/\d{2,4}),\s*(\d{1,2}:\d{2}(?:\s*[aApP][mM])?)\s*-\s*(.*?):\s*(.*)$')
    
    with open(filepath, 'r', encoding='utf-8') as f:
        for line in f:
            match = pattern.match(line.strip())
            if match:
                date_str, time_str, sender, message = match.groups()
                
                # Check if it's an image attachment
                # Usually it ends with (file attached) or similar, but let's just look for image extensions
                # WhatsApp images usually start with IMG- and have .jpg extension
                if '(file attached)' in message.lower() or '<attached:' in message.lower() or message.lower().endswith('.jpg') or message.lower().endswith('.png'):
                    
                    # Extract the filename
                    # We match everything before .jpg/.jpeg/.png, including spaces and parentheses
                    filename_match = re.search(r'([^:]+\.(?:jpg|jpeg|png))', message, re.IGNORECASE)
                    
                    if filename_match:
                        filename = filename_match.group(1).strip()
                        metadata_list.append({
                            "filename": filename,
                            "sender": sender.strip(),
                            "date": date_str.strip(),
                            "time": time_str.strip(),
                            "chat_name": chat_name
                        })
                        
    return metadata_list

if __name__ == "__main__":
    # Simple test (will not do anything without a real file)
    print("Parser ready.")
