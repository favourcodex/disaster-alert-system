import os
import smtplib
from email.message import EmailMessage
from twilio.rest import Client

def send_sms_alert(to_phone: str, message_body: str):
    account_sid = os.getenv("TWILIO_ACCOUNT_SID", "YOUR_TWILIO_ACCOUNT_SID")
    auth_token = os.getenv("TWILIO_AUTH_TOKEN", "YOUR_TWILIO_AUTH_TOKEN")
    from_number = os.getenv("TWILIO_PHONE_NUMBER", "+1234567890")

    try:
        client = Client(account_sid, auth_token)
        client.messages.create(
            body=message_body,
            from_=from_number,
            to=to_phone
        )
        return True
    except Exception as e:
        print(f"SMS Error: {e}")
        return False

def send_email_alert(to_email: str, subject: str, content: str):
    smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", 465))
    sender_email = os.getenv("SENDER_EMAIL", "your_email@gmail.com")
    sender_password = os.getenv("SENDER_PASSWORD", "your_app_password")

    msg = EmailMessage()
    msg.set_content(content)
    msg["Subject"] = subject
    msg["From"] = sender_email
    msg["To"] = to_email

    try:
        with smtplib.SMTP_SSL(smtp_server, smtp_port) as server:
            server.login(sender_email, sender_password)
            server.send_message(msg)
        return True
    except Exception as e:
        print(f"Email Error: {e}")
        return False

def send_email_alert(recipient: str, subject: str, message: str):
    print(f"[EMAIL MOCK] To: {recipient} | Subject: {subject} | Body: {message}")

def send_sms_alert(phone: str, message: str):
    print(f"[SMS MOCK] To: {phone} | Body: {message}")