# LLM Router API

A FastAPI-based gateway for routing LLM-related requests to appropriate backend services.

## Features

- **Unified Endpoint**: Single API endpoint for all LLM operations
- **Task-based Routing**: Automatically routes requests to the correct backend based on task type
- **Text & File Support**: Handle both text payloads and file uploads (PDF)
- **Logback-style Logging**: JSON formatted logs with daily rotation
- **Swagger Documentation**: Interactive API documentation at `/docs`

## Quick Start

### Installation

```bash
pip install -r requirements.txt
```

### Configuration

Set environment variables or use defaults:

| Variable | Default | Description |
|----------|---------|-------------|
| `DOCAI_SUMMARY_API_BASE_URL` | `http://localhost:5000/api/docAI/v1` | Text processing backend URL |
| `PDF_SUMMARY_BASE_URL` | `http://localhost:5001` | PDF processing backend URL |
| `REQUEST_TIMEOUT` | `300` | Request timeout in seconds |
| `LOG_LEVEL` | `INFO` | Logging level |

### Run the Server

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

## API Documentation

Once running, access the interactive documentation:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Endpoint

### POST `/api/v1/llm-router`

Route LLM requests to appropriate backend services.

#### Request Parameters (Form Data)

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `payload_type` | string | Yes | `text` or `file` |
| `text` | string | Conditional | Required when `payload_type=text` |
| `task` | string | Yes | Task to perform |
| `files` | file[] | Conditional | Required when `payload_type=file` (max 5) |
| `batch_id` | string | No | Batch identifier |
| `request_id` | string | No | Request tracking ID |
| `user_id` | string | No | User identifier |
| `user_name` | string | No | User display name |

#### Supported Tasks

| Task | Description | Payload Type |
|------|-------------|--------------|
| `summary` | Generate text summary | text, file |
| `translate_en` | Translate to English | text |
| `translate` | Translate text | text |
| `rephrase` | Rephrase content | text |
| `remove_repetitions` | Remove repeated content | text |
| `professional` | Make text professional | text |
| `proofread` | Proofread text | text |
| `concise` | Make text concise | text |
| `regenerate` | Regenerate content | text |
| `refine` | Refine content | text |
| `upload-pdfs` | Upload PDF files | file |

## Example Requests

### Text Request

```bash
curl -X POST "http://localhost:8000/api/v1/llm-router" \
  -F "payload_type=text" \
  -F "task=summary" \
  -F "text=Your long text content here..." \
  -F "request_id=req-123" \
  -F "user_id=user-456"
```

### File Request

```bash
curl -X POST "http://localhost:8000/api/v1/llm-router" \
  -F "payload_type=file" \
  -F "task=upload-pdfs" \
  -F "files=@document1.pdf" \
  -F "files=@document2.pdf" \
  -F "request_id=req-789"
```

## Logging

Logs are stored in the `logs/` directory with daily rotation:
- Format: `app_log_llm_router_YYYYMMDD.log`
- Retention: 30 days
- Format: JSON (Logback-style)

### Log Example

```json
{"@timestamp": "2026-02-04T10:30:00.123Z", "level": "INFO", "thread": "MainThread", "logger": "api-gateway", "message": "Incoming request | request_id=req-123", "context": "default"}
```

## Project Structure

```
llm-chat-wrapper/
├── main.py           # FastAPI application
├── config.py         # Configuration settings
├── schemas.py        # Pydantic models
├── url_builder.py    # Route mapping and URL builder
├── app_logger.py     # Logging configuration
├── requirements.txt  # Dependencies
└── logs/             # Log files (daily rotation)
```
