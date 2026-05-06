# mail_sender.py

import smtplib
import os
import mimetypes
from email.message import EmailMessage
from email.utils import formataddr
from datetime import datetime

SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SENDER_EMAIL = "rjhansireddy.2008@gmail.com"
APP_PASSWORD = "gzsysbenwvpnafgo"
RECIPIENTS_FILE = "recipients.txt"

def get_latest_file(directory):
    files = [os.path.join(directory, f) for f in os.listdir(directory) if os.path.isfile(os.path.join(directory, f))]
    latest_file = max(files, key=os.path.getctime)
    return latest_file

def get_recipient_emails(file_path):
    with open(file_path, 'r') as f:
        return [line.strip() for line in f if line.strip()]

def send_email_with_attachment_and_content(*args):
    try:
        folder_path = "./profile"
        latest_file = get_latest_file(folder_path)
        recipient_emails = get_recipient_emails(RECIPIENTS_FILE)

        # Prepare dynamic content
        content_lines = [f"{i+1}. {param}" for i, param in enumerate(args)]
        email_body = "Details of the detected incident:\n\n" + "\n".join(content_lines)

        for recipient in recipient_emails:
            msg = EmailMessage()
            msg['From'] = formataddr(('Sender Name', SENDER_EMAIL))
            msg['To'] = recipient
            msg['Subject'] = f"Newly Detected incident"
            msg.set_content(email_body)

            mime_type, _ = mimetypes.guess_type(latest_file)
            mime_type, mime_subtype = mime_type.split('/')

            with open(latest_file, 'rb') as file:
                msg.add_attachment(file.read(),
                                   maintype=mime_type,
                                   subtype=mime_subtype,
                                   filename=os.path.basename(latest_file))

            with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
                server.starttls()
                server.login(SENDER_EMAIL, APP_PASSWORD)
                server.send_message(msg)
                print(f"Email sent successfully to {recipient}.")
    except Exception as e:
        print(f"Error in email sending: {e}")
