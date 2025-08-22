from dotenv import load_dotenv, find_dotenv
import os

load_dotenv(find_dotenv())

from langtrace_python_sdk import langtrace
langtrace.init(api_key=os.getenv("LANGTRACE_API_KEY"))

from pydantic import BaseModel
from crewai.flow import Flow, listen, start, and_, router
from crews.news_crew.news_crew import NewsCrew
from crews.creator_crew.creator_crew import CreatorCrew
from crews.media_crew.media_crew import MediaCrew
from util import get_news, ask_user_choice

class NewsState(BaseModel):
    topic: str = "AI"
    days: int = 1
    report: str = ""
    title: str = ""
    description: str = ""
    url: str = ""


class NewsFlow(Flow[NewsState]):

    @start()
    def generate_news(self):
        news = get_news(self.state.topic, self.state.days)
        return news

    @start()
    def analyse_channel(self):
        result = CreatorCrew().crew().kickoff(
            inputs={
                "topic": self.state.topic,
            }
        )
        self.report = result.raw

    @listen(generate_news)
    def filter_news(self, news):
        result = NewsCrew().crew().kickoff(
            inputs={
                "topic": self.state.topic,
                "news": str(news)
            }
        )
        return result.pydantic.data

    @router(filter_news)
    def user_choice(self, news):
        choice = ask_user_choice(news)
        if choice == -1:
            return "Fail"
        article = news[choice - 1]
        self.state.title = article.title
        self.state.description = article.description
        self.state.url = article.url
        return 'Done'

    @listen(and_('Done', analyse_channel))
    def create_post(self):
        MediaCrew().crew().kickoff(
            inputs={
                "title": self.state.title,
                "description": self.state.description,
                "url": self.state.url,
                "report" : self.state.report
            }
        )
        print("Post created successfully!")

    @listen("Fail")
    def Abort(self):
        print("Aborting the process")

if __name__ == "__main__":
    flow = NewsFlow()
    res = flow.kickoff()
    flow.plot()
