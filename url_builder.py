from typing import Dict, Tuple, List
from config import DOCAI_SUMMARY_API_BASE_URL,PDF_SUMMARY_BASE_URL



class RouteNotFoundError(Exception):
    pass


# -----------------------------
# Route Groups Definition
# -----------------------------
ROUTE_GROUPS: List[Dict[str, object]] = [
    {
        "tasks": [  "summary",
                    "translate_en",
                    "rephrase",
                    "remove_repetitions",
                    "translate",
                    "professional",
                    "proofread",
                    "concise",],
        "path": "/process",
        "method": "POST",
    },
    {
        "tasks": ["regenerate"],
        "path": "/regenerate",
        "method": "POST",
    },
    {
        "tasks": ["refine"],
        "path":  ["/refine"],
        "method": "POST",
    },
    {
        "tasks": ["upload-pdfs"],
        "path": "/upload-pdfs",
        "method": "POST",
    },
]


# -----------------------------
# Build task → route map once
# -----------------------------
TASK_ROUTE_MAP: Dict[str, Dict[str, str]] = {
    task: {"path": route["path"], "method": route["method"]}
    for route in ROUTE_GROUPS
    for task in route["tasks"]
}


# -----------------------------
# URL Builder
# -----------------------------
def build_relative_url(
    task: str,
    payload_type: str,
    request_id: str | None = None,
    batch_id: str | None = None,
) -> Tuple[str, str]:
    """
    Resolve final downstream URL and HTTP method.
    """

    if not task:
        raise RouteNotFoundError("task is required to resolve endpoint")

    if task not in TASK_ROUTE_MAP:
        raise RouteNotFoundError(f"Unsupported task: {task}")

    route = TASK_ROUTE_MAP[task]
    relative_path = route["path"]
    method = route["method"].upper()
    

    # Select base URL by payload type
    if payload_type == "text":
        base_url = DOCAI_SUMMARY_API_BASE_URL
    elif payload_type == "file" or (not batch_id is None and task=='summary'):
        base_url = PDF_SUMMARY_BASE_URL
    else:
        raise ValueError("payload_type must be 'text' or 'file'")

    # Optional query params
    """
    query_params = []
    if request_id:
        query_params.append(f"request_id={request_id}")
    if batch_id:
        query_params.append(f"batch_id={batch_id}")
        

    query_string = f"?{'&'.join(query_params)}" if query_params else ""

    final_url = f"{base_url}{relative_path}{query_string}"
    """
    final_url = f"{base_url}{relative_path}"

    return final_url, method
