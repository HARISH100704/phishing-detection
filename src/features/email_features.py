import re
from email import message_from_string

URGENCY_WORDS = [
    'urgent', 'immediately', 'verify', 'suspended', 'click here',
    'act now', 'expire', 'alert', 'warning', 'confirm your',
    'account locked', 'unusual activity', 'limited time'
]

def extract_email_features(raw_email: str) -> dict:
    """Extract features from a raw email string."""
    features = {}
    msg = message_from_string(raw_email)
    body = _get_body(msg)
    body_lower = body.lower()
    subject = msg.get('Subject', '')

    features['has_reply_to_mismatch'] = _check_reply_to_mismatch(msg)
    features['has_html_body'] = int('html' in (msg.get_content_type() or ''))
    features['subject_length'] = len(subject)
    features['subject_has_urgency'] = int(any(w in subject.lower() for w in URGENCY_WORDS))
    features['body_length'] = len(body)
    features['urgency_word_count'] = sum(body_lower.count(w) for w in URGENCY_WORDS)
    features['url_count'] = len(re.findall(r'https?://', body))
    features['has_ip_url'] = int(bool(re.search(r'https?://\d+\.\d+\.\d+\.\d+', body)))
    features['exclamation_count'] = body.count('!')
    features['caps_ratio'] = sum(1 for c in body if c.isupper()) / max(len(body), 1)

    return features

def _get_body(msg) -> str:
    if msg.is_multipart():
        for part in msg.walk():
            if part.get_content_type() == 'text/plain':
                try:
                    return part.get_payload(decode=True).decode(errors='ignore')
                except Exception:
                    return ''
    try:
        payload = msg.get_payload(decode=True)
        return payload.decode(errors='ignore') if payload else str(msg.get_payload() or '')
    except Exception:
        return ''

def _check_reply_to_mismatch(msg) -> int:
    from_addr = msg.get('From', '')
    reply_to = msg.get('Reply-To', '')
    if not reply_to:
        return 0
    from_domain = re.search(r'@([\w.]+)', from_addr)
    reply_domain = re.search(r'@([\w.]+)', reply_to)
    if from_domain and reply_domain:
        return int(from_domain.group(1) != reply_domain.group(1))
    return 0
