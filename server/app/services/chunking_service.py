from typing import List, Generator
from app.schemas.models import ParsedTranscriptEntry

def chunk_transcript(
    entries: List[ParsedTranscriptEntry], 
    chunk_size: int = 15
) -> Generator[List[ParsedTranscriptEntry], None, None]:
    """
    Yields chunks of the transcript entries.
    PRD Recommends: 5-15 entries per chunk.
    """
    for i in range(0, len(entries), chunk_size):
        yield entries[i:i + chunk_size]
