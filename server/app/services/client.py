import json
import re
from typing import List
from langchain_core.runnables import RunnableLambda
from langchain_core.prompt_values import PromptValue
import litellm

from app.schemas.models import TranscriptSegment, ParsedTranscriptEntry, FinancialEducationElement
from app.services.prompts import get_prompt_template
from app.core.config import settings


async def alitellm_call(prompt_value: PromptValue) -> str:
    messages = prompt_value.to_messages()
    formatted_messages = []
    for m in messages:
        if m.type == "human":
            formatted_messages.append({"role": "user", "content": m.content})
        elif m.type == "system":
            formatted_messages.append({"role": "system", "content": m.content})
        elif m.type == "ai":
            formatted_messages.append({"role": "assistant", "content": m.content})

    response = await litellm.acompletion(
        model=f"openrouter/{settings.default_model}",
        fallbacks=[f"openrouter/{settings.fallback_model}"],
        messages=formatted_messages,
        api_key=settings.openrouter_api_key,
        num_retries=3,
        extra_headers={
            "HTTP-Referer": settings.openrouter_site_url,
            "X-Title": settings.openrouter_site_name,
        }
    )
    return response.choices[0].message.content or ""


def parse_llm_json(raw: str) -> List[dict]:
    """Extract JSON array from LLM response and parse it."""
    if not raw or not raw.strip():
        return []
    cleaned = re.sub(r'^```(?:json)?\s*', '', raw.strip())
    cleaned = re.sub(r'\s*```$', '', cleaned)
    return json.loads(cleaned)


async def process_chunk_async(entries: List[ParsedTranscriptEntry]) -> List[TranscriptSegment]:
    if not entries:
        return []

    prompt = get_prompt_template()

    transcripts_formatted = [
        {"timestamp_str": e.timestamp_str, "text": e.text}
        for e in entries
    ]

    chain = prompt | RunnableLambda(alitellm_call)
    raw_output: str = await chain.ainvoke({
        "transcripts": json.dumps(transcripts_formatted, ensure_ascii=False, indent=2)
    })

    try:
        raw_list = parse_llm_json(raw_output)
    except (json.JSONDecodeError, ValueError):
        return []

    valid_categories = {"rational_data", "rational_tips", "emotional_fear", "emotional_hope", "moral"}
    valid_unsur = {"Financial Knowledge", "Financial Skills", "Financial Behavior"}

    segments = []
    for item in raw_list:
        classification = item.get("classification", "rational_data")
        if classification not in valid_categories:
            classification = "rational_data"

        unsur = item.get("unsur_edukasi_keuangan", "Financial Knowledge")
        if unsur not in valid_unsur:
            unsur = "Financial Knowledge"

        segments.append(TranscriptSegment(
            waktu=item.get("waktu", ""),
            pernyataan=item.get("pernyataan", ""),
            unsur_edukasi_keuangan=unsur,
            classification=classification,
            keterangan=item.get("keterangan", ""),
        ))

    return segments
