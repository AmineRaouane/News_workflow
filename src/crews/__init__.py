import os
from crewai import LLM
from dotenv import load_dotenv, find_dotenv

load_dotenv(find_dotenv())

llm = LLM(
    model="openai/gpt-oss-20b",
    api_base="http://127.0.0.1:1234/v1",
    temperature=0.6,
    api_key="local"
)

embedder={
    "provider": "cohere",
    "config": {
        "model": "embed-v4.0",
        "api_key": os.getenv("COHERE_API_KEY"),
    },
}
