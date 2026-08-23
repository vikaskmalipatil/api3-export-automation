import smtplib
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
        msg['From'] = config.get('SENDER_EMAIL') or config.get('SMTP_USERNAME')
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
                
        server = smtplib.SMTP(config.get('SMTP_HOST'), config.get('SMTP_PORT'))
        server.starttls()
        server.login(config.get('SMTP_USERNAME'), config.get('SMTP_PASSWORD'))
        server.send_message(msg)
        server.quit()
        return True, None
    except Exception as e:
        return False, str(e)
