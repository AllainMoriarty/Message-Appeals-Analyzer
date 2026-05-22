from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import StreamingResponse
import io
import asyncio

from app.services.parsers.json_parser import parse_json_transcript
from app.services.parsers.srt_parser import parse_srt_transcript
from app.services.chunking_service import chunk_transcript
from app.services.client import process_chunk_async
from app.services.excel_service import generate_excel_report

router = APIRouter()

@router.post("/analyze")
async def analyze_transcript(
    file: UploadFile = File(...),
    creator_name: str = Form(...),
    video_title: str = Form(...)
):
    # 1. Parse File
    content = await file.read()
    filename_lower = file.filename.lower()
    
    if filename_lower.endswith(".json"):
        try:
            entries = parse_json_transcript(content)
        except Exception as e:
            raise HTTPException(status_code=400, detail="Invalid JSON file.")
    elif filename_lower.endswith(".srt"):
        try:
            entries = parse_srt_transcript(content)
        except Exception as e:
            raise HTTPException(status_code=400, detail="Invalid SRT file.")
    else:
        raise HTTPException(status_code=400, detail="Unsupported file type. Use .srt or .json")
        
    if not entries:
        raise HTTPException(status_code=400, detail="Transcript is empty or could not be parsed.")

    # 2. Chunk and Process with LLM (concurrent with semaphore)
    all_segments = []
    
    chunks = list(chunk_transcript(entries, chunk_size=30))
    semaphore = asyncio.Semaphore(10)

    async def process_with_limit(chunk):
        async with semaphore:
            return await process_chunk_async(chunk)

    try:
        results = await asyncio.gather(*[process_with_limit(c) for c in chunks])
        for analyzed_segments in results:
            all_segments.extend(analyzed_segments)
    except Exception as e:
        print(f"Error processing chunk: {e}")
        raise HTTPException(status_code=500, detail=f"LLM processing failed: {str(e)}")

    if not all_segments:
        raise HTTPException(status_code=500, detail="Failed to classify any segments.")

    # 3. Generate Excel
    excel_file = generate_excel_report(all_segments, creator_name, video_title)
    
    # 4. Return as downloadable file
    return StreamingResponse(
        excel_file,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={
            "Content-Disposition": f"attachment; filename=Analysis_{creator_name}_{video_title}.xlsx"
        }
    )
