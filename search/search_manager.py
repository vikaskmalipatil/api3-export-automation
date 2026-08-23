import random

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
