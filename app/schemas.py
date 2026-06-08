from pydantic import BaseModel
from typing import Any

# Metadata returneras efter CSV-uppladdning
class DatasetInfo(BaseModel):
    rows: int
    columns: list[str]
    dtypes: dict[str, str]

# Inkommande fraga fran anvandaren
class AskRequest(BaseModel):
    question: str

# Svar fran AI-kedjan
class AskResponse(BaseModel):
    question: str
    answer: str
    model: str

# Indatamodell for PromptBuilder-steget
class PromptBuilderInput(BaseModel):
    question: str
    stats: dict[str, Any]

# Utdatamodell for PromptBuilder-steget
class PromptBuilderOutput(BaseModel):
    prompt: str

# Utdatamodell for LLMRunner-steget
class LLMRunnerOutput(BaseModel):
    raw_output: str

# Utdatamodell for ResponseParser-steget
class ResponseParserOutput(BaseModel):
    answer: str
