from dotenv import load_dotenv
import os
import requests
import json
import sys
from datetime import datetime, timedelta

# ── ENV yükle ──
load_dotenv()

API_KEY = os.getenv("TRELLO_API_KEY")
TOKEN   = os.getenv("TRELLO_TOKEN")
LIST_ID = os.getenv("TRELLO_LIST_ID")

# ── ENV check ──
if not all([API_KEY, TOKEN, LIST_ID]):
    print("❌ Error: Missing values in .env file.")
    print("   TRELLO_API_KEY, TRELLO_TOKEN and TRELLO_LIST_ID must all be set.")
    sys.exit(1)


# ── Load mock JSON from external file ──
def load_mock_data(filepath="mock_data.json"):
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        print(f"📂 Data loaded: {filepath}")
        return data
    except FileNotFoundError:
        print(f"❌ File not found: {filepath}")
        sys.exit(1)
    except json.JSONDecodeError:
        print(f"❌ Invalid JSON format: {filepath}")
        sys.exit(1)


# ── Create card ──
def create_card(title, description, due_date=None):
    url = "https://api.trello.com/1/cards"
    params = {
        "name":    title,
        "desc":    description,
        "idList":  LIST_ID,
        "key":     API_KEY,
        "token":   TOKEN,
    }

    if due_date:
        params["due"] = due_date

    response = requests.post(url, params=params)

    if response.status_code != 200:
        print(f"❌ Failed to create card. Status: {response.status_code} | {response.text}")
        sys.exit(1)

    card = response.json()
    print(f"  ✅ Card created: {card['name']}")
    return card["id"]


# ── Add label ──
def add_label(card_id, color="red"):
    url = f"https://api.trello.com/1/cards/{card_id}/labels"
    params = {
        "color": color,  # red = breaking, yellow = evergreen, green = analysis
        "key":   API_KEY,
        "token": TOKEN,
    }
    requests.post(url, params=params)


# ── Main function: each viral section → separate card ──
def process_json(data):
    video_title  = data["video_title"]
    video_url    = data["video_url"]
    channel      = data["channel"]
    published_at = data.get("published_at", "Unknown")
    sections     = data["viral_sections"]

    # Due date: published date + 2 days
    try:
        due = (datetime.fromisoformat(published_at) + timedelta(days=2)).isoformat()
    except Exception:
        due = None

    print(f"\n🎬 Processing: {video_title}")
    print(f"📢 Channel: {channel}")
    print(f"🔗 URL: {video_url}")
    print(f"📅 Published: {published_at}")
    print(f"─────────────────────────────────")

    for i, section in enumerate(sections, 1):
        description = f"""📺 Source: {video_url}
📢 Channel: {channel}
📅 Published: {published_at}

━━━━━━━━━━━━━━━━━━━━
🎯 Viral Moment:
{section['moment']}

━━━━━━━━━━━━━━━━━━━━
🐦 Tweet Suggestion:
{section['tweet']}

━━━━━━━━━━━━━━━━━━━━
⚙️ Created by automation | Pending approval"""

        card_id = create_card(
            title=f"🎙️ {video_title} | Tweet {i}/{len(sections)}",
            description=description,
            due_date=due
        )

        add_label(card_id, color="red")

    print(f"\n🎉 {len(sections)} cards successfully sent to Trello!")


# ── Çalıştır ──
if __name__ == "__main__":
    # Dışarıdan dosya yolu verilebilir: python3 script.py baska_dosya.json
    filepath = sys.argv[1] if len(sys.argv) > 1 else "mock_data.json"
    data = load_mock_data(filepath)
    process_json(data)