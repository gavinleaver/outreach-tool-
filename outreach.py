import csv
import json
import os
import anthropic
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail
import config

SENT_LOG = "sent.json"

def load_sent_log():
    if os.path.exists(SENT_LOG):
        with open(SENT_LOG, "r") as f:
            return json.load(f)
    return []

def save_sent_log(sent):
    with open(SENT_LOG, "w") as f:
        json.dump(sent, f, indent=2)

def generate_email(business_name, business_type):
    client = anthropic.Anthropic(api_key=config.CLAUDE_API_KEY)
    message = client.messages.create(
        model="claude-opus-4-7",
        max_tokens=500,
        messages=[
            {
                "role": "user",
                "content": f"""Write a short, friendly cold outreach email to a small business owner.

Business name: {business_name}
Business type: {business_type}
Sender name: {config.YOUR_NAME}

The email should:
- Be conversational and personal, like it was written by hand
- Never mention AI, automation, or software
- Mention that missed calls are a common problem for {business_type} businesses and cost them money
- Explain that we build custom workflows for small businesses that automatically follow up with missed callers — so no customer slips through the cracks
- Make it clear what we actually do: when someone calls and doesn't get an answer, they receive a quick, friendly message from the business keeping them engaged
- Make it clear this is completely hands-off on their end, they don't need to change anything about how they work
- Ask if they'd be open to a quick 10-minute call to learn more
- Be 3-4 short paragraphs max

Write only the email body, no subject line."""
            }
        ]
    )
    return message.content[0].text

def generate_subject(business_name, business_type):
    client = anthropic.Anthropic(api_key=config.CLAUDE_API_KEY)
    message = client.messages.create(
        model="claude-opus-4-7",
        max_tokens=50,
        messages=[
            {
                "role": "user",
                "content": f"Write a short, natural subject line for a cold email to {business_name}, a {business_type}. The email is about an AI system that follows up with missed callers. Write only the subject line, nothing else."
            }
        ]
    )
    return message.content[0].text.strip()

def send_email(to_email, subject, body):
    message = Mail(
        from_email=config.YOUR_EMAIL,
        to_emails=to_email,
        subject=subject,
        plain_text_content=body
    )
    sg = SendGridAPIClient(config.SENDGRID_API_KEY)
    sg.send(message)

def run():
    sent = load_sent_log()

    with open("businesses.csv", newline="") as f:
        reader = csv.DictReader(f)
        businesses = list(reader)

    print(f"Found {len(businesses)} businesses in list.")
    print(f"Already sent to {len(sent)} previously.\n")

    for biz in businesses:
        email = biz["email"].strip()
        name = biz["name"].strip()
        biz_type = biz["type"].strip()

        if email in sent:
            print(f"Skipping {name} — already sent.")
            continue

        print(f"Generating email for {name}...")
        body = generate_email(name, biz_type)
        subject = generate_subject(name, biz_type)

        print(f"Subject: {subject}")
        print(f"Sending to {email}...")
        send_email(email, subject, body)

        sent.append(email)
        save_sent_log(sent)
        print(f"Sent! Logged {email}.\n")

    print("Done.")

if __name__ == "__main__":
    run()
