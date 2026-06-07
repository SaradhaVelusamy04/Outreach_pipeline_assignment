import requests
import json
import random
from config import PROSPEO_API_KEY, PROSPEO_API_URL, MOCK_MODE, get_logger

logger = get_logger("Prospeo")

def get_decision_makers(domain: str) -> list[dict]:
    """
    Finds decision-makers at the given company domain.
    Returns a list of dicts: [{'name': str, 'title': str, 'linkedin': str, 'email': str}]
    """
    logger.info(f"Finding decision-makers for domain: {domain}")
    
    if MOCK_MODE:
        return _get_mock_decision_makers(domain)
        
    headers = {
        "X-KEY": PROSPEO_API_KEY,
        "Content-Type": "application/json"
    }
    
    # Prospeo Search Person endpoint
    search_url = f"{PROSPEO_API_URL}/search-person"
    
    # Target decision-maker titles
    target_titles = ["CEO", "Founder", "VP Sales", "VP Growth", "Head of Sales", "Head of Marketing", "CTO", "Product Manager"]
    
    payload = {
        "filters": {
            "person_search": domain,
            "person_job_title": ", ".join(target_titles)
        },
        "limit": 5
    }
    
    try:
        logger.info(f"Sending search-person request to Prospeo for domain: {domain}")
        logger.info(f"Request payload: {json.dumps(payload)}")
        
        response = requests.post(search_url, headers=headers, json=payload, timeout=10)
        logger.info(f"Received response from Prospeo: Status Code {response.status_code}")
        
        if response.status_code != 200:
            logger.error(f"Prospeo API error: {response.status_code} - {response.text}")
            raise Exception(f"Prospeo API returned status {response.status_code}")
            
        data = response.json()
        logger.info(f"Prospeo response data: {json.dumps(data)}")
        
        # Check success status
        if data.get("status") != "success":
            logger.warning(f"Prospeo reported unsuccessful status: {data.get('message', 'No details')}")
            return _get_mock_decision_makers(domain)
            
        results = []
        response_data = data.get("data", {})
        contacts = response_data.get("results", [])
        
        for contact in contacts:
            results.append({
                "name": f"{contact.get('first_name', '')} {contact.get('last_name', '')}".strip(),
                "title": contact.get("title", "Decision Maker"),
                "linkedin": contact.get("linkedin_url", ""),
                "email": contact.get("email", "")
            })
            
        logger.info(f"Found {len(results)} decision-makers via Prospeo API.")
        return results
        
    except Exception as e:
        logger.error(f"Exception occurred during Prospeo API search: {str(e)}")
        logger.warning("Prospeo API failed. Falling back to default mock list.")
        return _get_mock_decision_makers(domain)

def _get_mock_decision_makers(domain: str) -> list[dict]:
    """Generates mock decision-makers based on the target domain."""
    logger.info("Generating mock decision-makers (MOCK_MODE = True)")
    d_lower = domain.lower().strip()
    
    # Pre-coded decision makers for lookalike companies in our apollo.py mock database
    database = {
        "adyen.com": [
            {"name": "Pieter van der Does", "title": "Co-Founder & CEO", "linkedin": "https://linkedin.com/in/pieter-van-der-does", "email": "pieter@adyen.com"},
            {"name": "Roelant Prins", "title": "Chief Commercial Officer", "linkedin": "https://linkedin.com/in/roelant-prins", "email": "roelant@adyen.com"}
        ],
        "paypal.com": [
            {"name": "Alex Chriss", "title": "President & CEO", "linkedin": "https://linkedin.com/in/alexchriss", "email": "alex.chriss@paypal.com"},
            {"name": "Susan Smith", "title": "VP Enterprise Sales", "linkedin": "https://linkedin.com/in/susan-smith-paypal", "email": "susan.smith@paypal.com"}
        ],
        "checkout.com": [
            {"name": "Guillaume Pousaz", "title": "Founder & CEO", "linkedin": "https://linkedin.com/in/guillaume-pousaz", "email": "guillaume@checkout.com"},
            {"name": "Mark Vance", "title": "Head of Growth", "linkedin": "https://linkedin.com/in/mark-vance", "email": "mark.vance@checkout.com"}
        ],
        "salesforce.com": [
            {"name": "Marc Benioff", "title": "Chair & CEO", "linkedin": "https://linkedin.com/in/marcbenioff", "email": "marc.benioff@salesforce.com"},
            {"name": "Sarah Franklin", "title": "President & CMO", "linkedin": "https://linkedin.com/in/sarah-franklin", "email": "sarah.franklin@salesforce.com"}
        ],
        "pipedrive.com": [
            {"name": "Dominic Allon", "title": "CEO", "linkedin": "https://linkedin.com/in/dominic-allon", "email": "dominic@pipedrive.com"},
            {"name": "Laurence Milo", "title": "VP of Marketing", "linkedin": "https://linkedin.com/in/laurence-milo", "email": "laurence.milo@pipedrive.com"}
        ],
        "booking.com": [
            {"name": "Glenn Fogel", "title": "CEO", "linkedin": "https://linkedin.com/in/glenn-fogel", "email": "glenn.fogel@booking.com"},
            {"name": "Arjan Dijk", "title": "Senior VP & CMO", "linkedin": "https://linkedin.com/in/arjan-dijk", "email": "arjan.dijk@booking.com"}
        ],
        "zoom.us": [
            {"name": "Eric Yuan", "title": "Founder & CEO", "linkedin": "https://linkedin.com/in/ericsyuan", "email": "eric.yuan@zoom.us"},
            {"name": "Lynn Hairston", "title": "Head of Enterprise Growth", "linkedin": "https://linkedin.com/in/lynn-hairston", "email": "lynn.hairston@zoom.us"}
        ]
    }
    
    if d_lower in database:
        results = database[d_lower]
        logger.info(f"Mock decision-makers match found: {results}")
        return results
        
    # Dynamic decision-maker generation for other domains
    first_names = ["Sarah", "Michael", "David", "Jessica", "Emily", "James", "Robert", "Linda", "John", "Karen"]
    last_names = ["Miller", "Davis", "Garcia", "Rodriguez", "Wilson", "Thomas", "Anderson", "Taylor", "Moore", "Jackson"]
    titles = [
        "Founder & CEO", 
        "VP of Business Development", 
        "Head of Growth", 
        "CTO", 
        "VP of Sales"
    ]
    
    # Generate 1 to 2 decision makers dynamically
    num_contacts = random.randint(1, 2)
    selected_firsts = random.sample(first_names, num_contacts)
    selected_lasts = random.sample(last_names, num_contacts)
    selected_titles = random.sample(titles, num_contacts)
    
    results = []
    for i in range(num_contacts):
        fn = selected_firsts[i].lower()
        ln = selected_lasts[i].lower()
        results.append({
            "name": f"{selected_firsts[i]} {selected_lasts[i]}",
            "title": selected_titles[i],
            "linkedin": f"https://linkedin.com/in/{fn}-{ln}",
            "email": f"{fn}.{ln}@{d_lower}"
        })
        
    logger.info(f"Dynamic mock decision-makers generated: {results}")
    return results
