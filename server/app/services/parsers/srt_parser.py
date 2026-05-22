import re
from typing import List
from app.schemas.models import ParsedTranscriptEntry

def parse_time_str_to_seconds(time_str: str) -> float:
    # 00:00:01,000
    time_str = time_str.replace(',', '.')
    parts = time_str.split(':')
    if len(parts) == 3:
        hours, minutes, seconds = parts
        return int(hours) * 3600 + int(minutes) * 60 + float(seconds)
    elif len(parts) == 2:
        minutes, seconds = parts
        return int(minutes) * 60 + float(seconds)
    return 0.0

def format_timestamp(seconds: float) -> str:
    from app.services.parsers.json_parser import format_timestamp as format_ts
    return format_ts(seconds)

def parse_srt_transcript(content: bytes) -> List[ParsedTranscriptEntry]:
    text = content.decode("utf-8")
    # Split by double newline to get blocks
    blocks = re.split(r'\n\s*\n', text.replace('\r\n', '\n'))
    entries = []
    
    for block in blocks:
        lines = block.strip().split('\n')
        if len(lines) >= 3:
            # line 0: index
            # line 1: timestamp a --> b
            # line 2+: text
            time_match = re.search(r'([\d:,.]+)\s*-->\s*([\d:,.]+)', lines[1])
            if time_match:
                start_str = time_match.group(1)
                end_str = time_match.group(2)
                start = parse_time_str_to_seconds(start_str)
                end = parse_time_str_to_seconds(end_str)
                transcript_text = " ".join(lines[2:]).strip()
                
                if transcript_text:
                    entries.append(ParsedTranscriptEntry(
                        start_time=start,
                        end_time=end,
                        text=transcript_text,
                        timestamp_str=format_timestamp(start)
                    ))
    return entries
