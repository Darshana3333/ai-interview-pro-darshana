import random
import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", 587))
SMTP_USERNAME = os.getenv("SMTP_USERNAME")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")
MAIL_FROM = os.getenv("MAIL_FROM")

def send_verification_email(email: str, token: str):
    """
    Sends a real verification email using SMTP.
    """
    if not SMTP_USERNAME or not SMTP_PASSWORD:
        print("[SMTP] Credentials not configured. Falling back to console log.")
        print(f"[VERIFICATION] Code for {email}: {token}")
        return False

    try:
        msg = MIMEMultipart()
        msg['From'] = "darshana.interview.ai@gmail.com"
        msg['To'] = email
        msg['Subject'] = "Verify your AI Interview Pro Account"

        body = f"""
        Welcome to AI Interview Pro!
        
        Please use the following 6-digit code to verify your account:
        
        VERIFICATION CODE: {token}
        
        This code is valid for 5 minutes.
        
        If you did not request this, please ignore this email.
        """
        msg.attach(MIMEText(body, 'plain'))

        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SMTP_USERNAME, SMTP_PASSWORD)
        server.send_message(msg)
        server.quit()
        
        print(f"[EMAIL] Success: Real email sent to {email}")
        return True
    except Exception as e:
        print(f"[EMAIL] Error: Failed to send email to {email}")
        # Log the error safely without possible unicode issues in some environments
        try:
            print(f"Details: {str(e)}")
        except:
            print("Details: (could not print error message)")
        return False

def generate_verification_token():
    return str(random.randint(100000, 999999))
