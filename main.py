from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from typing import List
import httpx

from schemas import GatewayRequest
from app_logger import logger
from config import REQUEST_TIMEOUT
from url_builder import build_relative_url, RouteNotFoundError

API_DESCRIPTION = """
## LLM Router API

A unified gateway for routing LLM-related requests to appropriate backend services.

### Features
- **Text Processing**: Route text payloads for summarization, translation, rephrasing, and more
- **File Processing**: Upload and process PDF files (up to 5 files per request)
- **Task-based Routing**: Automatically routes to the correct backend based on task type

### Supported Tasks
| Task | Description |
|------|-------------|
| `summary` | Generate text summary |
| `translate_en` | Translate to English |
| `translate` | Translate text |
| `rephrase` | Rephrase content |
| `remove_repetitions` | Remove repeated content |
| `professional` | Make text professional |
| `proofread` | Proofread text |
| `concise` | Make text concise |
| `regenerate` | Regenerate content |
| `refine` | Refine content |
| `upload-pdfs` | Upload PDF files |

### Payload Types
- `text`: For text-based processing
- `file`: For file uploads (PDF)
"""

app = FastAPI(
    title="LLM Router API",
    description=API_DESCRIPTION,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_tags=[
        {"name": "Router", "description": "LLM routing operations"}
    ],
)


@app.post(
    "/api/v1/llm-router",
    tags=["Router"],
    summary="Route LLM requests to backend services",
    response_description="Response from the downstream service",
)
async def gateway(
    payload_type: str = Form(..., description="Type of payload: 'text' or 'file'"),
    text: str = Form(None, description="Text content to process (required when payload_type='text')"),
    batch_id: str = Form(None, description="Batch identifier for grouped requests"),
    task: str = Form(None, description="Task to perform: summary, translate_en, rephrase, etc."),
    request_id: str = Form(None, description="Unique request identifier for tracking"),
    user_id: str = Form(None, description="User identifier"),
    user_name: str = Form(None, description="User display name"),
    files: List[UploadFile] = File(None, description="Files to upload (max 5, required when payload_type='file')"),
):
    """
    Route LLM requests to appropriate backend services based on task and payload type.

    - **Text payloads**: Routed to DocAI Summary API
    - **File payloads**: Routed to PDF Summary API
    """
    logger.info(
        f"Incoming request | request_id={request_id} | user_id={user_id} "
        f"| payload_type={payload_type} | task={task}"
    )

    # ----------------------------
    # Resolve URL + HTTP Method
    # ----------------------------
    try:
        final_url, http_method = build_relative_url(
            task=task,
            payload_type=payload_type,
            request_id=request_id,
            batch_id=batch_id,
        )
    except RouteNotFoundError as e:
        logger.error(str(e))
        raise HTTPException(status_code=400, detail=str(e))
    except ValueError as e:
        logger.error(str(e))
        raise HTTPException(status_code=400, detail=str(e))

    logger.info(f"Resolved endpoint | {http_method} {final_url}")

    async with httpx.AsyncClient(timeout=REQUEST_TIMEOUT) as client:

        # ----------------------------
        # FILE PAYLOAD
        # ----------------------------
        if payload_type == "file":
            if not files:
                raise HTTPException(
                    status_code=400,
                    detail="files are mandatory when payload_type=file",
                )
            if len(files) > 5:
                raise HTTPException(
                    status_code=400,
                    detail="Maximum 5 files allowed",
                )

            logger.info(f"Forwarding file request | files_count={len(files)}")

            data = {
                "payload_type": payload_type,
                "text": text,
                "batch_id": batch_id,
                "task": task,
                "request_id": request_id,
                "user_id": user_id,
                "user_name": user_name,
            }

            multipart_files = [
                ("files", (f.filename, await f.read(), f.content_type))
                for f in files
            ]

            response = await client.request(
                method=http_method,
                url=final_url,
                data=data,
                files=multipart_files,
            )

        # ----------------------------
        # TEXT PAYLOAD
        # ----------------------------
        elif payload_type == "text":
            if not text:
                raise HTTPException(
                    status_code=400,
                    detail="text is mandatory when payload_type=text",
                )

            payload = GatewayRequest(
                payload_type=payload_type,
                text=text,
                batch_id=batch_id,
                task=task,
                request_id=request_id,
                user_id=user_id,
                user_name=user_name,
            ).dict(exclude_none=True)

            logger.info("Forwarding text request")

            response = await client.request(
                method=http_method,
                url=final_url,
                json=payload,
            )

        else:
            raise HTTPException(
                status_code=400,
                detail="Invalid payload_type",
            )

    logger.info(f"Downstream response | status_code={response.status_code}")

    # ----------------------------
    # Exact response passthrough
    # ----------------------------
    content_type = response.headers.get("content-type", "")
    if "application/json" in content_type:
        return response.json()
    return response.text
