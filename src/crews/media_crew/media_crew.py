from crewai import Agent, Crew, Process, Task, LLM
from crewai.project import CrewBase, agent, crew, task
from crewai.agents.agent_builder.base_agent import BaseAgent
from crewai_tools import WebsiteSearchTool

from crews import llm, embedder
from util import Post

from typing import List

manager = Agent(
    role="media Crew Manager",
    goal="Coordinate content creation and research; delegate tasks to specialists.",
    backstory="Experienced media professional with a background in journalism and content strategy.",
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
class MediaCrew:
    """Media Crew"""

    agents: List[BaseAgent]
    tasks: List[Task]
    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def deep_researcher(self) -> Agent:
        return Agent(
            config=self.agents_config["deep_researcher"],
            llm=llm,
            Reasoning=True,
            verbose=True,
            tools=[
                WebsiteSearchTool(
                    config={
                        "embedder": embedder
                    }
                )
            ]
        )

    @agent
    def content_writer(self) -> Agent:
        return Agent(
            config=self.agents_config["content_writer"],
            llm=llm,
            Reasoning=True,
            verbose=True,
            embedder=embedder,
        )

    @task
    def create_post(self) -> Task:
        return Task(
            config=self.tasks_config["create_post"],
            output_file="output/media_post.json",
            create_directory=True,
            output_pydantic=Post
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
