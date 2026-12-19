import os
import smtplib
from email.message import EmailMessage
from dotenv import load_dotenv

load_dotenv()


def send_email(recipient, subject, body):
    message = EmailMessage()

    message["From"] = os.getenv("EMAIL_ADDRESS")
    message["To"] = recipient
    message["Subject"] = subject

    message.set_content(body)

    with smtplib.SMTP_SSL(
        "smtp.gmail.com", 465, timeout=10
    ) as server:
        server.login(
            os.getenv("EMAIL_ADDRESS"),
            os.getenv("EMAIL_PASSWORD")
        )

        server.send_message(message)


def notify_roommate(name):
    test_mode = os.getenv("TEST_MODE", "true").lower() == "true"

    if test_mode:
        recipient = os.getenv("TEST_EMAIL")
    else:
        recipient = os.getenv(name.upper() + "_EMAIL")

    if not recipient:
        raise ValueError(f"No email configured for {name}")

    subject = "Trash Duty: It's your turn!"

    body = (
        f"Hey {name}!\n\n"
        "The trash can is full, and it's your turn "
        "to take it out.\n\n"
        "Please mark the trash as taken out on "
        "the Trash Duty website when you're done.\n\n"
        "Thanks!\n"
        "Trash Duty Bot"
    )

    send_email(recipient, subject, body)

    print(f"Notification sent for {name}")


if __name__ == "__main__":
    notify_roommate("Andy")