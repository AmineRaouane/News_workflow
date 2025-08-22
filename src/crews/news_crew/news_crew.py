from crewai import Agent, Crew, Process, Task, LLM
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent

from crews import llm
from tools.tools import XTool, RerankerTool
from util import Articles

from typing import List

manager = Agent(
    role="News Crew Manager",
    goal="Coordinate filtering, and ranking news; delegate tasks to specialists.",
    backstory="Experienced editor orchestrating a multi-step news pipeline.",
    llm= LLM(
        model="openai/gpt-oss-20b",
        api_base="http://127.0.0.1:1234/v1",
        temperature=0.2,
        api_key="local",
    ),
    allow_delegation=True,
    verbose=True,
)

@CrewBase
class NewsCrew:
    """News Crew"""

    agents: List[BaseAgent]
    tasks: List[Task]
    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def news_consistency_agent(self) -> Agent:
        return Agent(
            config=self.agents_config["news_consistency_agent"],
            llm=llm,
            Reasoning=True,
            tools=[
                XTool()
            ],
            verbose=True,
        )

    @agent
    def news_ranker(self) -> Agent:
        return Agent(
            config=self.agents_config["news_ranker"],
            llm=llm,
            Reasoning=True,
            tools=[
                RerankerTool()
            ],
            verbose=True,
        )

    @task
    def filter_news(self) -> Task:
        return Task(
            config=self.tasks_config["filter_news"],
            output_pydantic=Articles
        )

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,
            tasks=self.tasks,
            process=Process.hierarchical,
            manager_agent=manager,
            verbose=True,
        )
