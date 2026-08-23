import smtplib
from email.message import EmailMessage
import os
from config import Config

def send_email(recipient, subject, content, attachment_path=None):
    """
    Sends an email to a single recipient.
    Returns (True, None) on success, (False, error_msg) on failure.
    """
    if not Config.SMTP_HOST or not Config.SMTP_USERNAME or not Config.SMTP_PASSWORD:
        return False, "SMTP configuration is incomplete. Please check your settings."
        
    msg = EmailMessage()
    msg['Subject'] = subject
    msg['From'] = Config.SENDER_EMAIL or Config.SMTP_USERNAME
    msg['To'] = recipient
    msg.set_content(content)
    
    if attachment_path and os.path.exists(attachment_path):
        import mimetypes
        ctype, encoding = mimetypes.guess_type(attachment_path)
        if ctype is None or encoding is not None:
            ctype = 'application/octet-stream'
        maintype, subtype = ctype.split('/', 1)
        
        with open(attachment_path, 'rb') as f:
            msg.add_attachment(f.read(),
                               maintype=maintype,
                               subtype=subtype,
                               filename=os.path.basename(attachment_path))
                               
    try:
        if Config.SMTP_PORT == 465:
            server = smtplib.SMTP_SSL(Config.SMTP_HOST, Config.SMTP_PORT)
        else:
            server = smtplib.SMTP(Config.SMTP_HOST, Config.SMTP_PORT)
            server.starttls()
            
        server.login(Config.SMTP_USERNAME, Config.SMTP_PASSWORD)
        server.send_message(msg)
        server.quit()
        return True, None
    except Exception as e:
        return False, str(e)
