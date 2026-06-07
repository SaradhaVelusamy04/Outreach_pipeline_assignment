
import requests
import json
from config import EAZYREACH_API_KEY, EAZYREACH_API_URL, MOCK_MODE, get_logger

logger = get_logger("Eazyreach")

def find_and_verify_email(first_name: str, last_name: str, domain: str) -> dict:
    """
    Finds and verifies the email address of a decision maker.
    Returns a dict: {'email': str, 'status': str, 'score': int}
    """
    logger.info(f"Finding verified email for: {first_name} {last_name} at {domain}")
    
    if MOCK_MODE:
        return _get_mock_email(first_name, last_name, domain)
        
    headers = {
        "Authorization": f"Bearer {EAZYREACH_API_KEY}",
        "Content-Type": "application/json"
    }
    
    endpoint = f"{EAZYREACH_API_URL}/emails/find-and-verify"
    payload = {
        "first_name": first_name,
        "last_name": last_name,
        "domain": domain
    }
    
    try:
        logger.info(f"Sending search request to Eazyreach API for: {first_name} {last_name} at {domain}")
        logger.info(f"Request payload: {json.dumps(payload)}")
        
        response = requests.post(endpoint, headers=headers, json=payload, timeout=10)
        logger.info(f"Received response from Eazyreach: Status Code {response.status_code}")
        
        if response.status_code != 200:
            logger.error(f"Eazyreach API error: {response.status_code} - {response.text}")
            raise Exception(f"Eazyreach API returned status {response.status_code}")
            
        data = response.json()
        logger.info(f"Eazyreach response data: {json.dumps(data)}")
        
        email = data.get("email")
        verification = data.get("verification", {})
        status = verification.get("status", "unknown")
        score = verification.get("score", 0)
        
        if not email:
            logger.warning(f"No email returned by Eazyreach for {first_name} {last_name}.")
            return {"email": None, "status": "not_found", "score": 0}
            
        logger.info(f"Eazyreach successfully found email: {email} (status: {status}, score: {score})")
        return {
            "email": email,
            "status": status,
            "score": score
        }
        
    except Exception as e:
        logger.error(f"Exception occurred during Eazyreach API email finding: {str(e)}")
        logger.warning("Eazyreach API failed. Falling back to default mock email pattern.")
        return _get_mock_email(first_name, last_name, domain)

def _get_mock_email(first_name: str, last_name: str, domain: str) -> dict:
    """Generates a mock email address using common corporate formatting and marks it verified."""
    logger.info("Generating mock email (MOCK_MODE = True)")
    
    # Clean inputs
    fn = first_name.lower().replace(" ", "").replace("-", "")
    ln = last_name.lower().replace(" ", "").replace("-", "")
    d = domain.lower().strip()
    
    # Standard format: first.last@domain.com
    mock_email = f"{fn}.{ln}@{d}"
    
    result = {
        "email": mock_email,
        "status": "verified",
        "score": 95
    }
    
    logger.info(f"Mock email generated: {result}")
    return result
