from enum import Enum
from typing import List
from pydantic import BaseModel, Field, RootModel

class MessageAppealCategory(str, Enum):
    RATIONAL_DATA = "rational_data"
    RATIONAL_TIPS = "rational_tips"
    EMOTIONAL_FEAR = "emotional_fear"
    EMOTIONAL_HOPE = "emotional_hope"
    MORAL = "moral"

class FinancialEducationElement(str, Enum):
    KNOWLEDGE = "Financial Knowledge"
    SKILLS = "Financial Skills"
    BEHAVIOR = "Financial Behavior"

class TranscriptSegment(BaseModel):
    waktu: str = Field(description="Timestamp of the statement, e.g., '00:02:08'")
    pernyataan: str = Field(description="Consolidated statement / Unit Pencatatan")
    unsur_edukasi_keuangan: FinancialEducationElement = Field(description="Financial education element per OECD 2020")
    classification: MessageAppealCategory = Field(description="The message appeal classification")
    keterangan: str = Field(description="Reasoning for the classification in Indonesian")

class LLMOutput(RootModel[List[TranscriptSegment]]):
    """The LLM returns a raw JSON array of transcript segments."""

class ParsedTranscriptEntry(BaseModel):
    start_time: float
    end_time: float
    text: str
    timestamp_str: str  # Format MM:SS or HH:MM:SS
