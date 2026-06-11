import smtplib
import requests
import os
from email.mime.text import MIMEText
from loguru import logger

def send_slack_alert(message: str, threat_score: int):
    webhook = os.getenv("SLACK_WEBHOOK_URL")
    if not webhook:
        return
    color = "#ff0000" if threat_score >= 80 else "#ff9900" if threat_score >= 60 else "#ffcc00"
    payload = {
        "attachments": [{
            "color": color,
            "title": f"🚨 Phishing Alert — Threat Score: {threat_score}/100",
            "text": message,
            "footer": "AI Phishing Detection System"
        }]
    }
    try:
        requests.post(webhook, json=payload, timeout=5)
        logger.info("Slack alert sent")
    except Exception as e:
        logger.error(f"Slack alert failed: {e}")

def send_email_alert(subject: str, body: str):
    smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", 587))
    smtp_user = os.getenv("SMTP_USER")
    smtp_pass = os.getenv("SMTP_PASS")
    alert_to = os.getenv("ALERT_TO")

    if not all([smtp_user, smtp_pass, alert_to]):
        logger.warning("Email alert not configured in .env")
        return

    msg = MIMEText(body)
    msg['Subject'] = subject
    msg['From'] = smtp_user
    msg['To'] = alert_to

    try:
        with smtplib.SMTP(smtp_host, smtp_port) as server:
            server.starttls()
            server.login(smtp_user, smtp_pass)
            server.send_message(msg)
        logger.info(f"Email alert sent to {alert_to}")
    except Exception as e:
        logger.error(f"Email alert failed: {e}")
