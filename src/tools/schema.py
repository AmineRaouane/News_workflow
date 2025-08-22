from typing import List
from pydantic import BaseModel, Field

class TopicInput(BaseModel):
    """Input schema for XTool."""
    topic: str = Field(..., description="The topic for the tool to work with.")

class RerankerToolInput(BaseModel):
    """Input schema for RerankerTool."""
    title: str = Field(..., description="The title of the news article.")
    description: str = Field(..., description="The description of the news article.")

class RerankerToolInputs(BaseModel):
    """Input schema for RerankerTool."""
    articles: List[RerankerToolInput] = Field(..., description="List of articles to re-rank.")
    query: str = Field(..., description="The query to rank articles against.")
