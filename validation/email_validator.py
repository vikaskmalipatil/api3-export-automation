import re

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
