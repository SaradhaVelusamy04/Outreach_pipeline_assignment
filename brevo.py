import requests
import json
from config import BREVO_API_KEY, BREVO_API_URL, BREVO_SENDER_EMAIL, BREVO_SENDER_NAME, MOCK_MODE, get_logger

logger = get_logger("Brevo")

def send_email(to_email: str, to_name: str, subject: str, html_content: str) -> bool:
    """
    Sends an email using Brevo's Transactional Email API.
    Returns True if successful, False otherwise.
    """
    logger.info(f"Attempting to send email to: {to_name} <{to_email}>")
    
    if MOCK_MODE:
        return _simulate_send_email(to_email, to_name, subject, html_content)
        
    headers = {
        "api-key": BREVO_API_KEY,
        "Content-Type": "application/json",
        "Accept": "application/json"
    }
    
    # Brevo Transactional Email Endpoint
    endpoint = f"{BREVO_API_URL}/smtp/email"
    
    payload = {
        "sender": {
            "name": BREVO_SENDER_NAME,
            "email": BREVO_SENDER_EMAIL
        },
        "to": [
            {
                "email": to_email,
                "name": to_name
            }
        ],
        "subject": subject,
        "htmlContent": html_content
    }
    
    try:
        logger.info(f"Sending SMTP request to Brevo API for recipient: {to_email}")
        logger.info(f"Request payload: {json.dumps(payload)}")
        
        response = requests.post(endpoint, headers=headers, json=payload, timeout=10)
        logger.info(f"Received response from Brevo: Status Code {response.status_code}")
        
        if response.status_code in (200, 201, 202):
            data = response.json()
            message_id = data.get("messageId", "unknown")
            logger.info(f"Email sent successfully. Brevo Message ID: {message_id}")
            return True
        else:
            logger.error(f"Brevo API failed to send email. Status: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        logger.error(f"Exception occurred during email transmission via Brevo: {str(e)}")
        return False

def _simulate_send_email(to_email: str, to_name: str, subject: str, html_content: str) -> bool:
    """Simulates sending an email by logging it and rendering a mockup on the terminal."""
    logger.info("Simulating email transmission (MOCK_MODE = True)")
    
    # Strip HTML tags for clean console display (simplistic text conversion)
    import re
    text_content = re.sub('<[^<]+?>', '', html_content)
    text_content = "\n".join([line.strip() for line in text_content.split("\n") if line.strip()])
    
    # Render simulated email in a beautiful frame
    border = "=" * 80
    email_view = f"""
{border}
SIMULATED EMAIL DISPATCH (Brevo API Mock)
{border}
From:    {BREVO_SENDER_NAME} <{BREVO_SENDER_EMAIL}>
To:      {to_name} <{to_email}>
Subject: {subject}
{'-' * 80}
Body:
{text_content}
{border}
"""
    print(email_view)
    logger.info("Simulated email printed successfully to console.")
    return True
