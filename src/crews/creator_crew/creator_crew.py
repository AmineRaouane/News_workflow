from crewai import Agent, Crew, Process, Task, LLM
from crewai.agents.agent_builder.base_agent import BaseAgent
from crewai.project import CrewBase, agent, crew, task
from crewai_tools import YoutubeChannelSearchTool

from crews import llm, embedder
from tools.tools import XTool, LinkedinTool

from typing import List

output_file = "output/report.txt"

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
class CreatorCrew:
    """Creator Crew"""

    agents: List[BaseAgent]
    tasks: List[Task]
    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    @agent
    def x_creator_analyzer(self) -> Agent:
        return Agent(
            config=self.agents_config["x_creator_analyzer"],
            llm=llm,
            Reasoning=True,
            verbose=True,
            tools=[
                XTool()
            ]
        )

    @agent
    def linkedin_creator_analyzer(self) -> Agent:
        return Agent(
            config=self.agents_config["linkedin_creator_analyzer"],
            llm=llm,
            Reasoning=True,
            verbose=True,
            tools=[
                LinkedinTool()
            ]
        )

    @agent
    def youtube_creator_analyzer(self) -> Agent:
        return Agent(
            config=self.agents_config["youtube_creator_analyzer"],
            llm=llm,
            Reasoning=True,
            verbose=True,
            tools=[
                YoutubeChannelSearchTool(
                    config={
                        "embedder": embedder
                    }
                )
            ]
        )

    @task
    def multi_platform_content_analysis(self) -> Task:
        return Task(
            config=self.tasks_config["multi_platform_content_analysis"],
            output_file=output_file,
            create_directory=True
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
