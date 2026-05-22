
# PRD — Message Appeals Analysis System
 
## Project Overview
 
A web-based application for analyzing persuasion/message appeals from transcript files (`.srt` or `.json`) using LLM classification.
 
The system processes transcript data, classifies each message into one persuasion category, generates structured analysis, computes summary statistics, and exports the result into an Excel (`.xlsx`) file.
 
The system is stateless:
- no database
- no persistent storage
- file-in → processing → file-out
---
 
# Goals
 
## Primary Goals
 
- Upload transcript file (`.srt` or `.json`)
- Analyze each transcript segment using LLM
- Classify persuasion/message appeals
- Generate Excel report automatically
- Provide recapitulatory statistics
- Support Indonesian language transcripts
---
 
# Non-Goals
 
The following are NOT included in v1:
 
- Authentication
- Database
- User history
- Multi-user persistence
- Vector database
- RAG
- Fine-tuning model
- Real-time streaming analysis
- Background job queue
- Video/audio upload
---
 
# Tech Stack
 
## Backend
 
- FastAPI
- LangChain
- LiteLLM
- Pandas
- NumPy
- OpenPyXL
- Pydantic
## Frontend
 
- Streamlit
## LLM Provider
 
Using:
- LiteLLM
Connected to:
- OpenRouter
Primary model:
- `deepseek/deepseek-v4-flash`
Fallback model:
- `minimax/minimax-m2.5`
---
 
# Supported Input Formats
 
## 1. SRT File
 
Example:
 
```srt
1
00:00:01,000 --> 00:00:05,000
Kalau asing keluar, semua saham anjlok.
 
2
00:00:06,000 --> 00:00:10,000
Tahun ini target saya 100%.
```
 
## 2. JSON File
 
Example structure:
 
```json
[
  {
    "start": 0.0,
    "end": 5.34,
    "transcript": "Kalau asing keluar, semua saham anjlok.",
    "speaker": "SPEAKER_00"
  }
]
```
 
Ignored fields:
 
- embedding
- language
- unused metadata
---
 
# Output Format
 
Output: `.xlsx`
 
Generated sheets: **2 sheets**
 
---
 
## Sheet 1 — Coding Sheet
 
### Header Block (Rows 1–2)
 
Row 1 — Title spanning all columns:
 
```
CODING SHEET – Analisis Isi: Message Appeals dalam Konten Edukasi Keuangan YouTube {nama_kreator}
```
 
Row 2 — Metadata spanning all columns:
 
```
Video: {judul_video}  |  Durasi: {durasi}  |  Jumlah Unit Analisis: {total_segmen}
```
 
### Column Headers (Row 3)
 
| Column | Header |
|--------|--------|
| A | No |
| B | Waktu |
| C | Pesan (Unit Pencatatan) |
| D | Rational Appeals — Informasi / Data |
| E | Rational Appeals — Tips Praktis |
| F | Emotional Appeals — Fear (Ketakutan) |
| G | Emotional Appeals — Hope (Harapan) |
| H | Moral Appeals — Konsekuensi Moral |
| I | Keterangan / Alasan |
 
The column headers D–H are grouped under two merged header rows:
 
```
D–E  →  Rational Appeals
F–G  →  Emotional Appeals
H    →  Moral Appeals Konsekuensi Moral
```
 
### Data Rows (Row 4 onward)
 
Each transcript segment occupies one row:
 
| No | Waktu | Pesan (Unit Pencatatan) | Informasi / Data | Tips Praktis | Fear (Ketakutan) | Hope (Harapan) | Konsekuensi Moral | Keterangan / Alasan |
|----|-------|--------------------------|-----------------|--------------|-----------------|----------------|-------------------|----------------------|
| 1 | 00:00:00 | Kasus FTX gitu. Udah beberapa exchange sebenernya drop kan. | | | ✓ | | | Menceritakan pengalaman negatif kejatuhan exchange sebagai peringatan risiko |
| 2 | 00:00:54 | PNL tidak akurat karena harus ditranslate dua kali... | ✓ | | | | | Menjelaskan mekanisme teknis cara kerja PNL secara faktual |
 
Rules:
 
- Only ONE column among D–H receives a `✓` per row (one label per segment)
- All other appeal columns remain empty for that row
- `Keterangan / Alasan` is always filled with an explanation in Indonesian
---
 
## Sheet 2 — Rekapitulasi
 
### Header Block (Row 1)
 
Row 1 — Title spanning all columns:
 
```
REKAPITULASI FREKUENSI MESSAGE APPEALS
```
 
### Column Headers (Row 2)
 
| Column | Header |
|--------|--------|
| A | No |
| B | Kategori |
| C | Sub-Kategori |
| D | Frekuensi |
| E | Persentase (%) |
 
### Data Rows (Rows 3–7)
 
Fixed 5 rows, one per sub-category:
 
| No | Kategori | Sub-Kategori | Frekuensi | Persentase (%) |
|----|----------|--------------|-----------|----------------|
| 1 | Rational Appeal | Informasi / Data | 36 | 73.5% |
| 2 | Rational Appeal | Tips Praktis | 6 | 12.2% |
| 3 | Emotional Appeal | Fear (Ketakutan) | 5 | 10.2% |
| 4 | Emotional Appeal | Hope (Harapan) | 2 | 4.1% |
| 5 | Moral Appeal | Konsekuensi Moral | 0 | 0.0% |
 
### Total Row
 
| | | TOTAL | {sum_frekuensi} | 100.0% |
 
Rules:
 
- Frekuensi = count of `✓` per category from Sheet 1
- Persentase = (Frekuensi / Total) × 100, formatted to 1 decimal place with `%`
- Total always equals the total number of transcript segments analyzed
---
 
# Classification Categories
 
Only ONE label allowed per transcript segment.
 
## Rational Appeals
 
### Informasi / Data (`rational_data`)
 
Characteristics:
 
- data
- statistics
- factual explanation
- analytical reasoning
Example:
 
- "Data menunjukkan ROI meningkat 30%"
### Tips Praktis (`rational_tips`)
 
Characteristics:
 
- practical tips
- strategy
- actionable advice
Example:
 
- "Gunakan DCA untuk mengurangi risiko"
## Emotional Appeals
 
### Fear / Ketakutan (`emotional_fear`)
 
Characteristics:
 
- fear
- anxiety
- threat
- loss aversion
Example:
 
- "Kalau asing keluar semua saham bisa anjlok"
### Hope / Harapan (`emotional_hope`)
 
Characteristics:
 
- optimism
- dreams
- future success
- aspiration
Example:
 
- "Portofolio bisa naik 100% tahun ini"
## Moral Appeals
 
### Konsekuensi Moral (`moral`)
 
Characteristics:
 
- ethics
- morality
- responsibility
- social obligation
Example:
 
- "Kita harus membantu sesama investor"
---
 
# System Architecture
 
```text
Frontend (Streamlit)
        ↓
FastAPI Backend
        ↓
File Parser
        ↓
Transcript Chunking
        ↓
LangChain Pipeline
        ↓
LiteLLM
        ↓
OpenRouter LLM
        ↓
Structured JSON Output
        ↓
Validation Layer
        ↓
Pandas DataFrame
        ↓
Excel Generator
        ↓
Return XLSX File
```
 
---
 
# Recommended Folder Structure
 
```text
project/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes.py
│   │   ├── services/
│   │   │   ├── transcript_service.py
│   │   │   ├── recap_service.py
│   │   │   └── excel_service.py
│   │   ├── parsers/
│   │   │   ├── srt_parser.py
│   │   │   └── json_parser.py
│   │   ├── llm/
│   │   │   ├── client.py
│   │   │   ├── prompts.py
│   │   │   └── output_parser.py
│   │   ├── schemas/
│   │   │   └── models.py
│   │   ├── utils/
│   │   │   └── helpers.py
│   │   └── main.py
│   │
│   ├── requirements.txt
│   ├── .env                  ← environment variables (never commit to git)
│   └── .env.example          ← safe template to commit
│
├── frontend/
│   ├── app.py
│   └── requirements.txt
│
└── README.md
```
 
---
 
# Environment Variables
 
## `.env` File (backend)
 
Located at `backend/.env`. This file is **never committed to version control** — add it to `.gitignore`.
 
```env
# OpenRouter API Key
OPENROUTER_API_KEY=sk-or-xxxxxxxxxxxxxxxxxxxxxxxxxxxx
 
# Default LLM model (primary)
DEFAULT_MODEL=deepseek/deepseek-v4-flash
 
# Fallback LLM model (used if primary fails)
FALLBACK_MODEL=minimax/minimax-m2.5
 
# Optional: HTTP referer sent to OpenRouter (recommended by OpenRouter docs)
OPENROUTER_SITE_URL=http://localhost:8000
OPENROUTER_SITE_NAME=Message Appeals Analyzer
```
 
## `.env.example` File (backend)
 
A safe placeholder template committed to git so other developers know what variables are required:
 
```env
# OpenRouter API Key — get yours at https://openrouter.ai/keys
OPENROUTER_API_KEY=
 
# Default LLM model (primary)
# Primary: deepseek/deepseek-v4-flash | Fallback: minimax/minimax-m2.5
DEFAULT_MODEL=deepseek/deepseek-v4-flash
 
# Fallback LLM model (used if primary fails)
FALLBACK_MODEL=minimax/minimax-m2.5
 
# Optional: HTTP referer for OpenRouter
OPENROUTER_SITE_URL=
OPENROUTER_SITE_NAME=
```
 
## Loading in Python
 
Use `python-dotenv` to load the `.env` at startup:
 
```python
from dotenv import load_dotenv
import os
 
load_dotenv()
 
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
DEFAULT_MODEL = os.getenv("DEFAULT_MODEL", "deepseek/deepseek-v4-flash")
FALLBACK_MODEL = os.getenv("FALLBACK_MODEL", "minimax/minimax-m2.5")
```
 
Add `python-dotenv` to `backend/requirements.txt`.
 
## Supported Model Values
 
| Variable | Value | Provider | Role |
|----------|-------|----------|------|
| `DEFAULT_MODEL` | `deepseek/deepseek-v4-flash` | DeepSeek via OpenRouter | Primary |
| `FALLBACK_MODEL` | `minimax/minimax-m2.5` | MiniMax via OpenRouter | Fallback |
 
---
 
# Backend Workflow
 
## Step 1 — Upload File
 
User uploads:
 
- `.srt` or `.json`
## Step 2 — Parse Transcript
 
### SRT Parsing
 
Extract:
 
- timestamp
- transcript text
### JSON Parsing
 
Extract:
 
- start
- end
- transcript
Ignore:
 
- embeddings
## Step 3 — Chunking
 
The transcript is grouped into chunks before sending to LLM.
 
Recommended:
 
- 5–15 transcript entries per chunk
Reason:
 
- lower token cost
- better contextual consistency
- faster inference
## Step 4 — Prompting
 
Use:
 
- few-shot prompting
Reason:
 
- persuasion classification is nuanced
- improves consistency significantly
---
 
# LLM Structured Output
 
The LLM MUST return strict JSON.
 
Example:
 
```json
[
  {
    "waktu": "00:00:05",
    "pesan": "Kalau asing keluar semua saham bisa anjlok",
    "classification": "emotional_fear",
    "keterangan": "Menggunakan rasa takut terhadap kerugian pasar"
  }
]
```
 
---
 
# Validation Rules
 
Use Pydantic validation.
 
Rules:
 
- classification must be enum: `rational_data`, `rational_tips`, `emotional_fear`, `emotional_hope`, `moral`
- all required fields mandatory
- invalid JSON triggers retry
---
 
# LangChain Usage
 
LangChain is used ONLY for:
 
- prompt templating
- structured output parsing
- pipeline chaining
NOT using:
 
- agents
- tools
- LangGraph
- memory
Simple chain:
 
```python
prompt | llm | parser
```
 
---
 
# LiteLLM Responsibilities
 
LiteLLM handles:
 
- provider abstraction
- OpenRouter integration
- retry handling
- fallback models
- token accounting
---
 
# FastAPI Endpoints
 
## Health Check
 
```http
GET /health
```
 
Response:
 
```json
{
  "status": "ok"
}
```
 
## Analyze Transcript
 
```http
POST /analyze
```
 
Multipart form:
 
- `file` — `.srt` or `.json`
- `creator_name` — string (for Sheet 1 title)
- `video_title` — string (for Sheet 1 metadata)
- `model` — selected LLM model string
Response:
 
- downloadable `.xlsx`
---
 
# Frontend Features (Streamlit)
 
## Main Features
 
### File Upload
 
Supported:
 
- `.srt`
- `.json`
### Metadata Input
 
Fields:
 
- Creator / channel name
- Video title
### Model Selection
 
Fixed models (no dropdown needed — model is set via `.env`):
 
- Primary: `deepseek/deepseek-v4-flash`
- Fallback: `minimax/minimax-m2.5` (auto-triggered on failure)
### Processing Indicator
 
Show:
 
- loading spinner
- progress status
### Download Result
 
Download generated `.xlsx`
 
---
 
# Error Handling
 
## Invalid File Format
 
Return:
 
- unsupported file type error
## Invalid JSON Structure
 
Return:
 
- malformed transcript JSON
## LLM Failure
 
Retry:
 
- max 3 retries
Fallback:
 
- automatically switch to `minimax/minimax-m2.5` if `deepseek/deepseek-v4-flash` fails after max retries
## Invalid LLM Output
 
Use:
 
- parser retry
- JSON correction retry
---
 
# Performance Considerations
 
## Token Optimization
 
Avoid:
 
- sending full transcript at once
Use:
 
- chunking
## Parallel Processing
 
Possible future optimization:
 
- async chunk processing
Not required in v1.
 
---
 
# Security Considerations
 
## File Restrictions
 
Allow only:
 
- `.srt`
- `.json`
## File Size Limit
 
Recommended:
 
- max 50 MB
## No Persistent Storage
 
Files processed in-memory or temporary directory only. Files deleted after response.
 
---
 
# Success Metrics
 
## Functional Success
 
- valid `.xlsx` generated with 2 sheets (Coding Sheet + Rekapitulasi)
- successful classification (one label per segment)
- recap counts and percentages computed correctly
## Quality Success
 
- consistent label classification
- low invalid JSON rate
- minimal hallucination
- `Keterangan / Alasan` column populated meaningfully in Indonesian
---
 
# Development Priority
 
## MVP Scope
 
Required:
 
- upload file
- parse transcript
- classify transcript
- generate xlsx (2 sheets, matching coding sheet format)
- download xlsx
Everything else is optional.