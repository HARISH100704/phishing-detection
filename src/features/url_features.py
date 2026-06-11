import re
import tldextract
import ipaddress
from urllib.parse import urlparse

SUSPICIOUS_TLDS = {'.tk', '.ml', '.ga', '.cf', '.gq', '.xyz', '.top', '.work'}
PHISHING_KEYWORDS = [
    'login', 'verify', 'secure', 'account', 'update', 'banking',
    'confirm', 'paypal', 'ebay', 'amazon', 'password', 'signin'
]

def extract_url_features(url: str) -> dict:
    """Extract 17 features from a URL for phishing detection."""
    features = {}
    parsed = urlparse(url)
    ext = tldextract.extract(url)

    features['url_length'] = len(url)
    features['domain_length'] = len(ext.domain)
    features['path_length'] = len(parsed.path)
    features['dot_count'] = url.count('.')
    features['hyphen_count'] = url.count('-')
    features['at_count'] = url.count('@')
    features['question_count'] = url.count('?')
    features['equals_count'] = url.count('=')
    features['slash_count'] = url.count('/')
    features['subdomain_count'] = len(ext.subdomain.split('.')) if ext.subdomain else 0
    features['has_ip'] = _is_ip_address(ext.domain)
    features['has_https'] = 1 if parsed.scheme == 'https' else 0
    features['suspicious_tld'] = 1 if f'.{ext.suffix}' in SUSPICIOUS_TLDS else 0
    features['has_phishing_keyword'] = int(any(k in url.lower() for k in PHISHING_KEYWORDS))
    features['has_redirect'] = 1 if '/redirect' in url or 'url=' in url.lower() else 0
    features['digit_ratio'] = sum(c.isdigit() for c in url) / max(len(url), 1)
    features['special_char_ratio'] = sum(not c.isalnum() for c in url) / max(len(url), 1)

    return features

def _is_ip_address(domain: str) -> int:
    try:
        ipaddress.ip_address(domain)
        return 1
    except ValueError:
        return 0
