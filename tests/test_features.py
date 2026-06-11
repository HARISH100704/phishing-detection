from src.features.url_features import extract_url_features
from src.features.email_features import extract_email_features

def test_url_features_phishing():
    url = "http://192.168.1.1/paypal-login/verify?account=true"
    feats = extract_url_features(url)
    assert feats['has_ip'] == 1
    assert feats['has_https'] == 0
    assert feats['has_phishing_keyword'] == 1

def test_url_features_legitimate():
    url = "https://www.google.com/search?q=hello"
    feats = extract_url_features(url)
    assert feats['has_https'] == 1
    assert feats['has_ip'] == 0

def test_email_features():
    raw = "From: noreply@paypal-secure.net\nReply-To: attacker@evil.com\nSubject: URGENT: Verify now!\n\nYour account is suspended. Click here immediately to verify!"
    feats = extract_email_features(raw)
    assert feats['subject_has_urgency'] == 1
    assert feats['urgency_word_count'] > 0
    assert feats['has_reply_to_mismatch'] == 1
