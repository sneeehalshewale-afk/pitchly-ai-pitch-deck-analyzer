# AI Startup Pitch Deck Analyzer

A small FastAPI application that extracts revenue, user/customer counts and funding asks from a startup pitch-deck PDF using an LLM. It flags multiple distinct claims for human review and returns slide-level evidence.

## Features
- Upload a PDF through a simple web page or `/docs`.
- Extract selectable text with PyMuPDF.
- Use an LLM through Groq's OpenAI-compatible API.
- Return structured JSON with metric, slide number and supporting quote.
- Flag multiple different values for review.
- Does not store uploaded PDFs.

## Requirements
- Python 3.10+
- A Groq API key (or adapt `get_client()` for another OpenAI-compatible provider).

## Setup (Windows PowerShell)
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```
Open `.env`, add your API key, then run:
```powershell
uvicorn app:app --reload
```
Open http://127.0.0.1:8000 and upload a PDF. API docs: http://127.0.0.1:8000/docs

## Setup (macOS/Linux)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Add your key to .env
uvicorn app:app --reload
```

## Example API
`POST /analyze` with multipart form field `file` containing a PDF.

## Example output shape
```json
{
  "slides_with_text": 3,
  "extracted_metrics": {
    "company_name": "DemoPay",
    "revenue": [
      {"value": "₹50 lakh annual revenue", "slide": 2, "evidence": "Annual revenue: ₹50 lakh"},
      {"value": "₹75 lakh annual revenue", "slide": 3, "evidence": "Revenue run rate: ₹75 lakh"}
    ],
    "users": [{"value": "10,000 registered users", "slide": 2, "evidence": "10,000 registered users"}],
    "funding_ask": [{"value": "₹2 crore", "slide": 3, "evidence": "Seeking ₹2 crore"}],
    "notes": []
  },
  "inconsistencies": [
    {
      "metric": "revenue",
      "status": "review_required",
      "message": "Multiple different values were stated. Check whether periods, currencies or metric definitions explain the difference."
    }
  ]
}
```
The example is illustrative. Your actual output depends on the uploaded PDF and model response.

## Important limitations
- Text extraction does not perform OCR. Scanned PDFs may return no text.
- A different revenue value may refer to a different time period or definition. The app flags it for human review rather than declaring it an error.
- LLM output is not guaranteed to be correct. Always check the evidence against the PDF.
- Do not commit `.env` or publish API keys.

## Design
PDF upload -> PyMuPDF text extraction -> LLM structured extraction -> conflict flagging -> JSON response.

## FAISS / embeddings bonus
Not included in this baseline version. Add semantic retrieval as a separate, tested feature only after the core workflow works. Do not claim FAISS/RAG support until it is implemented and demonstrated.
