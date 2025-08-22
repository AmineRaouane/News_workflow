from pydantic import BaseModel, Field
from dotenv import load_dotenv, find_dotenv
from datetime import datetime, timedelta
import requests
import os
import time

load_dotenv(find_dotenv())

class Article(BaseModel):
    title: str = Field(..., description="The title of the article.")
    description: str = Field(..., description="The description of the article.")
    url: str = Field(..., description="The URL of the article. from the data source")

class Articles(BaseModel):
    data: list[Article]

class Post(BaseModel):
    X_post: str = Field(..., description="The content of X post.")
    Linkedin_post: str = Field(..., description="The content of the LinkedIn post.")
    Youtube_post: str = Field(..., description="The content of the YouTube post.")

def get_news(topic, days):
    start = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
    end = datetime.now().strftime('%Y-%m-%d')
    url = f"https://gnews.io/api/v4/top-headlines?q={topic}&lang=en&max=10&apikey={os.getenv('GNEWS_API_KEY')}&from={start}&to={end}"
    response = requests.get(url)
    articles = response.json().get("articles", [])
    articles = [{
            "id": article.get("id"),
            "title": article.get("title"),
            "content": article.get("content"),
            "url": article.get("url")
    } for article in articles]
    return articles


def ask_user_choice(articles):
    BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
    CHAT_ID = os.getenv("CHAT_ID")
    BASE_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"

    if not articles:
        print("No articles available.")
        return -1

    # Build the articles text
    lines = ["Available articles:", ""]
    for idx, article in enumerate(articles, start=1):
        title = (getattr(article, "title", "") or "").strip()
        desc = (getattr(article, "description", "") or "").strip()
        lines.append(f"{idx}. {title}")
        lines.append(f"   {desc}")
        lines.append("")
    articles_text = "\n".join(lines)

    requests.post(
        f"{BASE_URL}/sendMessage",
        data={"chat_id": CHAT_ID, "text": articles_text}
    )

    offset = None
    while True:
        resp = requests.get(f"{BASE_URL}/getUpdates", params={"offset": offset}).json()

        if resp.get("ok"):
            for update in resp["result"]:
                offset = update["update_id"] + 1
                if "message" in update and str(update["message"]["chat"]["id"]) == CHAT_ID:
                    text = update["message"].get("text")
                    if text and text.isdigit():
                        choice = int(text)
                        if 1 <= choice <= len(articles):
                            return choice - 1  # return index of chosen article
                        else:
                            requests.post(
                                f"{BASE_URL}/sendMessage",
                                data={"chat_id": CHAT_ID, "text": "Invalid choice, try again."}
                            )
        time.sleep(2)
