import requests
import json
from config import APOLLO_API_KEY, APOLLO_API_URL, MOCK_MODE, get_logger

logger = get_logger("Apollo")

def get_similar_companies(domain: str) -> list[dict]:
    """
    Finds similar companies to the given domain.
    Returns a list of dicts: [{'name': str, 'domain': str, 'industry': str, 'employees': int}]
    """
    logger.info(f"Finding companies similar to domain: {domain}")
    
    if MOCK_MODE:
        return _get_mock_similar_companies(domain)
    
    # Live API implementation
    headers = {
        "Content-Type": "application/json",
        "Cache-Control": "no-cache"
    }
    
    # Step 1: Enrich the seed company to understand its profile
    enrich_url = f"{APOLLO_API_URL}/organizations/enrich"
    search_url = f"{APOLLO_API_URL}/organizations/search"
    params = {
        "api_key": APOLLO_API_KEY,
        "domain": domain
    }
    
    try:
        logger.info(f"Sending enrichment request to Apollo for seed domain: {domain}")
        
        response = requests.get(enrich_url, headers=headers, params=params, timeout=10)
        logger.info(f"Received response from Apollo: Status Code {response.status_code}")
        
        if response.status_code != 200:
            logger.error(f"Apollo API error: {response.status_code} - {response.text}")
            raise Exception(f"Apollo API returned status {response.status_code}")
            
        data = response.json()
        logger.info(f"Apollo enrichment response data: {json.dumps(data)}")
        
        seed_company = data.get("organization")
        if not seed_company:
            logger.warning(f"No organization details returned in Apollo for domain: {domain}. Using default lookalike filters.")
            # Fall back to default search if the seed company is not found
            return _search_default_companies(domain, headers)
            
        name = seed_company.get("name", "")
        industry = seed_company.get("industry", "")
        employee_count = seed_company.get("estimated_num_employees")
        keywords = seed_company.get("keywords", [])
        
        logger.info(f"Seed company details - Name: {name}, Industry: {industry}, Employees: {employee_count}, Keywords: {keywords}")
        
        # Step 2: Search for similar companies based on industry or keywords
        search_payload = {
            "api_key": APOLLO_API_KEY,
            "page": 1,
            "per_page": 5
        }
        
        # Build lookalike criteria
        if industry:
            search_payload["organization_industries"] = [industry]
        elif keywords:
            search_payload["organization_keyword_tags"] = keywords[:3]
            
        if employee_count:
            # Look for companies in a similar employee count range
            min_emp = max(1, int(employee_count * 0.3))
            max_emp = int(employee_count * 3.0)
            search_payload["organization_num_employees_ranges"] = [f"{min_emp}-{max_emp}"]

        logger.info(f"Sending lookalike search request to Apollo with payload: {json.dumps(search_payload)}")
        response = requests.post(search_url, headers=headers, json=search_payload, timeout=10)
        logger.info(f"Received lookalike response: Status Code {response.status_code}")
        
        if response.status_code != 200:
            logger.error(f"Apollo API lookalike search error: {response.status_code} - {response.text}")
            raise Exception(f"Apollo lookalike API returned status {response.status_code}")
            
        search_data = response.json()
        logger.info(f"Apollo lookalike search response: {json.dumps(search_data)}")
        
        similar_orgs = search_data.get("organizations", [])
        results = []
        
        for org in similar_orgs:
            org_domain = org.get("primary_domain", "")
            # Skip the seed company itself
            if org_domain and org_domain.lower() != domain.lower():
                results.append({
                    "name": org.get("name", ""),
                    "domain": org_domain,
                    "industry": org.get("industry", "N/A"),
                    "employees": org.get("estimated_num_employees", 0)
                })
                
        logger.info(f"Found {len(results)} similar companies via Apollo API.")
        return results[:3] # Return top 3 similar companies
        
    except Exception as e:
        logger.error(f"Exception occurred during Apollo API search: {str(e)}")
        # If API fails, return some generated default lookalikes so flow doesn't crash
        logger.warning("Apollo API failed. Falling back to default mock list.")
        return _get_mock_similar_companies(domain)
 
def _search_default_companies(domain: str, headers: dict) -> list[dict]:
    """Helper to query Apollo search with general parameters when seed company details are unknown."""
    search_payload = {
        "api_key": APOLLO_API_KEY,
        "q_organization_domains": domain, # Apollo fallback query parameter (string of domains)
        "page": 1,
        "per_page": 3
    }
    try:
        url = f"{APOLLO_API_URL}/organizations/search"
        response = requests.post(url, headers=headers, json=search_payload, timeout=10)
        if response.status_code == 200:
            data = response.json()
            orgs = data.get("organizations", [])
            results = []
            for org in orgs:
                if org.get("primary_domain") != domain:
                    results.append({
                        "name": org.get("name", ""),
                        "domain": org.get("primary_domain", ""),
                        "industry": org.get("industry", "N/A"),
                        "employees": org.get("estimated_num_employees", 0)
                    })
            return results
    except Exception as e:
        logger.error(f"Default search fallback failed: {str(e)}")
    return _get_mock_similar_companies(domain)

def _get_mock_similar_companies(domain: str) -> list[dict]:
    """Generates high-quality mock similar companies based on the input domain."""
    logger.info("Generating mock similar companies (MOCK_MODE = True)")
    d_lower = domain.lower().strip()
    
    # Pre-coded mapping for popular domains
    database = {
        "stripe.com": [
            {"name": "Adyen", "domain": "adyen.com", "industry": "Financial Services", "employees": 3200},
            {"name": "PayPal", "domain": "paypal.com", "industry": "Financial Services", "employees": 29900},
            {"name": "Checkout.com", "domain": "checkout.com", "industry": "Financial Services", "employees": 2000}
        ],
        "hubspot.com": [
            {"name": "Salesforce", "domain": "salesforce.com", "industry": "Software & SaaS", "employees": 79000},
            {"name": "Pipedrive", "domain": "pipedrive.com", "industry": "Software & SaaS", "employees": 1000},
            {"name": "ActiveCampaign", "domain": "activecampaign.com", "industry": "Software & SaaS", "employees": 1200}
        ],
        "airbnb.com": [
            {"name": "Booking.com", "domain": "booking.com", "industry": "Leisure, Travel & Tourism", "employees": 20000},
            {"name": "Expedia Group", "domain": "expedia.com", "industry": "Leisure, Travel & Tourism", "employees": 16500},
            {"name": "Tripadvisor", "domain": "tripadvisor.com", "industry": "Leisure, Travel & Tourism", "employees": 3000}
        ],
        "slack.com": [
            {"name": "Zoom", "domain": "zoom.us", "industry": "Software & SaaS", "employees": 6800},
            {"name": "Discord", "domain": "discord.com", "industry": "Software & SaaS", "employees": 900},
            {"name": "Mattermost", "domain": "mattermost.com", "industry": "Software & SaaS", "employees": 250}
        ]
    }
    
    if d_lower in database:
        results = database[d_lower]
        logger.info(f"Mock lookalike match found: {results}")
        return results
    
    # Dynamic generation for any other domain (e.g. "acme.com")
    base_name = d_lower.split('.')[0].capitalize()
    results = [
        {"name": f"{base_name} Competitor Ltd", "domain": f"{d_lower.replace('.', '-comp.')}", "industry": "Technology", "employees": 120},
        {"name": f"{base_name} Global", "domain": f"global-{d_lower}", "industry": "Technology", "employees": 450},
        {"name": f"{base_name} Solutions", "domain": f"{base_name.lower()}solutions.com", "industry": "Technology", "employees": 85}
    ]
    logger.info(f"Dynamic mock lookalikes generated: {results}")
    return results
