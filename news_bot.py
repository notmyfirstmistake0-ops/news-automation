import os
import feedparser
import requests
from dotenv import load_dotenv
from datetime import datetime
from dateutil import parser as date_parser
from openai import OpenAI
from telegram import Bot

# Load .env
load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
RSS_FEEDS = os.getenv("RSS_FEEDS").split(",")

client = OpenAI(api_key=OPENAI_API_KEY)
bot = Bot(token=TELEGRAM_BOT_TOKEN)

def summarize(text):
    """Summarize text using GPT."""
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": "Summarize the text in 3 bullet points."},
            {"role": "user", "content": text}
        ]
    )

    return response.choices[0].message["content"]

def fetch_news():
    """Fetch and summarize top 5 articles."""
    summaries = []

    for feed in RSS_FEEDS:
        parsed = feedparser.parse(feed)
        entries = parsed.entries[:5]  # top 5

        for e in entries:
            title = e.title
            link = e.link

            content = f"{title}\n{link}"

            try:
                summary = summarize(content)
            except Exception:
                summary = "Error summarizing."

            summaries.append(
                f"📰 *{title}*\n{link}\n\n*Summary:*\n{summary}\n"
            )

    return "\n\n".join(summaries)

def send_to_telegram(message):
    bot.send_message(
        chat_id=TELEGRAM_CHAT_ID, 
        text=message, 
        parse_mode="Markdown"
    )

if __name__ == "__main__":
    news = fetch_news()
    send_to_telegram(news)
