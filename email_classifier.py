import google.generativeai as genai
from config import Config
import json

def configure_gemini():
    api_key = Config.GEMINI_API_KEY
    if api_key:
        genai.configure(api_key=api_key)
        return True
    return False

def classify_email_batch(emails):
    """
    Classifies a batch of emails using the Gemini API.
    Returns a dictionary mapping email -> 'BUSINESS' or 'INDIVIDUAL'.
    If the API fails or is not configured, falls back to basic heuristic classification.
    """
    if not configure_gemini():
        return heuristic_classification(emails)
        
    try:
        model = genai.GenerativeModel('gemini-1.5-flash')
        prompt = f"""
        Classify the following email addresses into either 'BUSINESS' or 'INDIVIDUAL'.
        'BUSINESS' refers to company or organizational domains (e.g., @company.com, @org.org).
        'INDIVIDUAL' refers to personal webmail providers (e.g., @gmail.com, @yahoo.com, @hotmail.com, @outlook.com).
        
        Return ONLY a JSON object where the keys are the email addresses and the values are the classification string.
        Do not include markdown blocks like ```json ... ```, just output the raw JSON object.
        
        Emails to classify:
        {json.dumps(emails)}
        """
        
        response = model.generate_content(prompt)
        text = response.text.strip()
        
        if text.startswith("```json"):
            text = text[7:]
        if text.endswith("```"):
            text = text[:-3]
            
        result = json.loads(text.strip())
        return result
        
    except Exception as e:
        print(f"Gemini API Classification failed: {e}")
        return heuristic_classification(emails)

def heuristic_classification(emails):
    """Fallback basic classification rule."""
    personal_domains = ['gmail.com', 'yahoo.com', 'hotmail.com', 'outlook.com', 'icloud.com', 'aol.com', 'protonmail.com']
    result = {}
    for email in emails:
        domain = email.split('@')[-1].lower() if '@' in email else ''
        if domain in personal_domains:
            result[email] = 'INDIVIDUAL'
        else:
            result[email] = 'BUSINESS'
    return result
