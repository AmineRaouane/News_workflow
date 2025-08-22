import os
from urllib import response
import tweepy
from typing import Type
from crewai.tools import BaseTool
from pydantic import BaseModel
from dotenv import load_dotenv, find_dotenv
from datetime import datetime, timedelta, timezone
from src.tools.schema import TopicInput, RerankerToolInputs
import yaml
import cohere
import requests

load_dotenv(find_dotenv())

class XTool(BaseTool):
    name: str = "X Tool"
    description: str = "This tool fetches and analyzes tweets related to a specific topic. It helps you gain insights from social media conversations."
    args_schema: Type[BaseModel] = TopicInput

    def _run(self, topic: str) -> str:
        client = tweepy.Client(bearer_token=os.getenv("X_TOKEN"))
        query = f"{topic} -is:retweet lang:en"
        end_time = datetime.now(timezone.utc)
        start_time = end_time - timedelta(days=1)
        tweets = client.search_recent_tweets(
            query=query,
            tweet_fields=["created_at", "public_metrics", "author_id", "conversation_id"],
            start_time=start_time,
            end_time=end_time,
            max_results=50
        )
        sorted_tweets = sorted(
            tweets.data,
            key=lambda t: t.public_metrics["like_count"] + t.public_metrics["retweet_count"],
            reverse=True
        )[:5]

        data = []
        for tw in sorted_tweets:
            tweet_info = f"Tweet:\n{tw.text}\n"
            tweet_info += "top comments:\n"

            replies = client.search_recent_tweets(
            query=f"conversation_id:{tw.conversation_id} to:{tw.author_id}",
            tweet_fields=["created_at", "public_metrics"],
            max_results=50
            )

            if replies.data:
                top_replies = sorted(
                    replies.data,
                    key=lambda r: r.public_metrics["like_count"] + r.public_metrics["retweet_count"],
                    reverse=True
                )[:5]

                for r in top_replies:
                    tweet_info += f"- {r.text}\n"
            else:
                tweet_info += "No replies found.\n"

            tweet_info += "--"
            data.append(tweet_info)

        return "\n\n".join(data)

class RerankerTool(BaseTool):
    name: str = "Reranker Tool"
    description: str = "This tool re-ranks tweets based on their relevance to a specific query topic."
    args_schema: Type[BaseModel] = RerankerToolInputs

    def _run(self, query: str, articles: RerankerToolInputs) -> str:
        co = cohere.ClientV2(os.getenv("COHERE_API_KEY"))
        docs = [{
            "Title": article.title,
            "Content": article.description,
        } for article in articles]
        yaml_docs = [yaml.dump(doc, sort_keys=False) for doc in docs]
        results = co.rerank(
            model="rerank-v3.5", query=query, documents=yaml_docs, top_n=min(len(docs), 5)
        )
        output = []
        for result in results['results']:
            output.append({
                **docs[result['index']],
                "relevance_score": result['relevance_score']
            })
        return output

class LinkedinTool(BaseTool):
    name: str = "Linkedin Tool"
    description: str = "This tool gives insights on high-performing Linkedin posts about a specific topic."
    args_schema: Type[BaseModel] = TopicInput

    def _run(self, topic: str) -> str:
        linkedin_url = f"https://www.linkedin.com/search/results/content/?keywords={topic}&origin=FACETED_SEARCH&sid=tP4&sortBy=%22date_posted%22"
        url = f"https://api.scrapfly.io/scrape?tags=player%2Cproject%3Adefault&asp=true&render_js=true&key={os.getenv('SCRAPFLY_API_KEY')}&url={linkedin_url}%2Fanything"
        response = requests.request("GET", url)
        data = response.json()
        print(data['result'])
        return data['result']
