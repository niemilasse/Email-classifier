
import imaplib
import os
import re
import csv

from email import policy
from email.parser import BytesParser
from dotenv import load_dotenv
from pathlib import Path

load_dotenv( Path(__file__).resolve().parent.parent / ".env")

IMAP_HOST = os.getenv("IMAP_HOST")
IMAP_PORT = int(os.getenv("IMAP_PORT", 993))
EMAIL_USER = os.getenv("EMAIL_USER")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")


def fetch_emails(limit=5):

    emails = []

    mail = imaplib.IMAP4_SSL(IMAP_HOST, IMAP_PORT)

    try:
        mail.login(EMAIL_USER, EMAIL_PASSWORD)

        status, _ = mail.select("INBOX", readonly=True)

        if status != "OK":
            raise RuntimeError("Could not open inbox")

        status, data = mail.search(None, "ALL")

        if status != "OK":
            raise RuntimeError("Could not search inbox")

        email_ids = data[0].split()
        latest_ids = email_ids[-limit:][::-1]

        for email_id in latest_ids:

            status, data = mail.fetch(
                email_id,
                "(UID BODY.PEEK[])"
            )

            if status != "OK":
                continue

            raw_email = None
            uid = None

            for part in data:
                if isinstance(part, tuple):
                    metadata = part[0]

                    uid_match = re.search(rb"UID (\d+)", metadata)

                    if uid_match:
                        uid = uid_match.group(1).decode()

                    raw_email = part[1]

            if raw_email is None or uid is None:
                continue

            msg = BytesParser(
                policy=policy.default
            ).parsebytes(raw_email)

            # Extract body
            body_part = msg.get_body(
                preferencelist=("plain",)
            )

            body = ""

            if body_part:
                try:
                    body = body_part.get_content()
                except Exception:
                    body = ""

            email_data = {
                "sender": str(msg["From"] or ""),
                "title": str(msg["Subject"] or ""),
                "date": str(msg["Date"] or ""),
                "uid": uid,
                "body": body
            }

            emails.append(email_data)

        return emails

    finally:
        try:
            mail.logout()
        except Exception:
            pass



if __name__ == "__main__":
    BASE_DIR = Path(__file__).resolve().parent
    ENV_PATH = BASE_DIR / ".env"

    print("Looking for .env at:", ENV_PATH)
    print("File exists:", ENV_PATH.exists())

    load_dotenv(ENV_PATH, override=True)

    IMAP_HOST = os.getenv("IMAP_HOST")
    IMAP_PORT = int(os.getenv("IMAP_PORT", "993"))

    EMAIL_USER = os.getenv("EMAIL_USER")
    EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")

    print("IMAP_HOST:", repr(IMAP_HOST))
    print("IMAP_PORT:", IMAP_PORT)
    print("EMAIL_USER loaded:", bool(EMAIL_USER))
    print("EMAIL_PASSWORD loaded:", bool(EMAIL_PASSWORD))

    messages = fetch_emails(limit=200)

    
    """with open("emails.csv", "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["title", "body"]
        )

        writer.writeheader()

        for msg in messages:
            writer.writerow({
                "title": msg["title"],
                "body": msg["body"]
            })"""
    
    """for msg in messages:
        print("\n-------------------------")
        print("From:", msg["sender"])
        print("title:", msg["title"])
        print("Date:", msg["date"])
        print("Body:", msg["body"][:500])
"""
    
