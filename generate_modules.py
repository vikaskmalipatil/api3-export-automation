import os

# --- validation/email_validator.py ---
def create_email_validator():
    with open('validation/email_validator.py', 'w') as f:
        f.write('''import re

def validate_email(email):
    if not email or not isinstance(email, str):
        return False
    email = email.strip().lower()
    # Basic syntax validation
    pattern = re.compile(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")
    if not pattern.match(email):
        return False
    # Reject obvious placeholders
    placeholders = ['example.com', 'test.com', 'yourdomain.com', 'domain.com']
    domain = email.split('@')[-1]
    if domain in placeholders:
        return False
    return True

def normalize_email(email):
    if not email or not isinstance(email, str):
        return ""
    return email.strip().lower()
''')

# --- search/search_manager.py ---
def create_search_manager():
    with open('search/search_manager.py', 'w') as f:
        f.write('''import random

def search_buyers(keyword, sources, intent_keywords):
    """
    Mock adapter that simulates discovering buyers from various sources.
    Returns a list of raw extracted buyer dictionaries.
    """
    results = []
    
    # Generate mock data based on keyword
    companies = ['Global Imports', 'Zen Retail', 'Harmony Wholesale', 'Eastern Trading Co', 'Mindful Supplies', 'Wellness Distributors']
    names = ['John Smith', 'Sarah Johnson', 'Michael Chen', 'Emma Davis', 'David Wilson', 'Lisa Wong']
    domains = ['globalimports.com', 'zenretail.net', 'harmonywholesale.co', 'easterntrading.com', 'mindfulsupplies.org', 'wellnessdistributors.com', 'gmail.com', 'yahoo.com']
    countries = ['USA', 'UK', 'Canada', 'Australia', 'Germany', 'France']
    
    num_results = random.randint(15, 35)
    
    for i in range(num_results):
        company = random.choice(companies) + f" {i}"
        name = random.choice(names)
        domain = random.choice(domains)
        source = random.choice(sources) if sources else 'Google'
        
        # Sometimes individual email, sometimes business
        if domain in ['gmail.com', 'yahoo.com']:
            email = f"{name.split()[0].lower()}.{i}@{domain}"
        else:
            email = f"purchasing@{domain}"
            
        # Introduce some bad data
        if random.random() < 0.1:
            email = "invalid-email-address"
        elif random.random() < 0.05:
            email = f"info@example.com"
            
        buyer = {
            'buyer_name': name,
            'company_name': company,
            'email': email,
            'website': f"https://www.{domain}" if domain not in ['gmail.com', 'yahoo.com'] else 'N/A',
            'country': random.choice(countries),
            'source_platform': source
        }
        results.append(buyer)
        
    return results
''')

# --- outreach/gmail_sender.py ---
def create_gmail_sender():
    with open('outreach/gmail_sender.py', 'w') as f:
        f.write('''import smtplib
from email.message import EmailMessage
import os
import time

def send_campaign_email(recipient_email, buyer_name, company_name, subject, content, attachment_path, config, demo_mode=False):
    """
    Sends an email using Gmail SMTP or simulates it in demo mode.
    Personalizes content if buyer_name or company_name are provided.
    """
    # Personalization
    personalized_content = content
    if buyer_name and buyer_name != 'N/A':
        greeting = f"Dear {buyer_name}"
        if company_name and company_name != 'N/A':
            greeting += f" from {company_name}"
        greeting += ","
    else:
        greeting = "Dear Sir/Madam,"
        
    personalized_content = personalized_content.replace("{greeting}", greeting)
    
    if demo_mode:
        time.sleep(0.5) # simulate delay
        return True, None
        
    try:
        msg = EmailMessage()
        msg['Subject'] = subject
        msg['From'] = config.SENDER_EMAIL or config.SMTP_USERNAME
        msg['To'] = recipient_email
        msg.set_content(personalized_content)
        
        if attachment_path and os.path.exists(attachment_path):
            import mimetypes
            ctype, encoding = mimetypes.guess_type(attachment_path)
            if ctype is None or encoding is not None:
                ctype = 'application/octet-stream'
            maintype, subtype = ctype.split('/', 1)
            
            with open(attachment_path, 'rb') as f:
                msg.add_attachment(f.read(), maintype=maintype, subtype=subtype, filename=os.path.basename(attachment_path))
                
        server = smtplib.SMTP(config.SMTP_HOST, config.SMTP_PORT)
        server.starttls()
        server.login(config.SMTP_USERNAME, config.SMTP_PASSWORD)
        server.send_message(msg)
        server.quit()
        return True, None
    except Exception as e:
        return False, str(e)
''')

if __name__ == '__main__':
    create_email_validator()
    create_search_manager()
    create_gmail_sender()
    print("Created modules.")
