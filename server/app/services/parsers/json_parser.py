import json
from typing import List
from app.schemas.models import ParsedTranscriptEntry
import math

def format_timestamp(seconds: float) -> str:
    hours = math.floor(seconds / 3600)
    minutes = math.floor((seconds % 3600) / 60)
    secs = math.floor(seconds % 60)
    if hours > 0:
        return f"{hours:02}:{minutes:02}:{secs:02}"
    return f"{minutes:02}:{secs:02}"

def parse_json_transcript(content: bytes) -> List[ParsedTranscriptEntry]:
    data = json.loads(content)
    entries = []
    for item in data:
        start = item.get("start", 0.0)
        end = item.get("end", 0.0)
        text = item.get("transcript", "").strip()
        if text:
            entries.append(ParsedTranscriptEntry(
                start_time=start,
                end_time=end,
                text=text,
                timestamp_str=format_timestamp(start)
            ))
    return entries
