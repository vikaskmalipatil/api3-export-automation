import pandas as pd
import re

def extract_emails_from_csv(file_path):
    """
    Extracts unique, valid emails from a CSV file.
    Tries to find a column named 'email' (case-insensitive) or containing 'email'.
    """
    try:
        df = pd.read_csv(file_path)
    except Exception as e:
        return False, f"Failed to read CSV: {str(e)}"
    
    email_col = None
    for col in df.columns:
        if 'email' in col.lower():
            email_col = col
            break
            
    if not email_col:
        return False, "Could not find an 'Email' column in the CSV file."
        
    emails = df[email_col].dropna().astype(str).tolist()
    
    # Remove duplicates
    emails = list(set(emails))
    
    # Validate emails
    valid_emails = []
    email_pattern = re.compile(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")
    for email in emails:
        email = email.strip()
        if email_pattern.match(email):
            valid_emails.append(email)
            
    return True, valid_emails
