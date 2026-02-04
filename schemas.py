from typing import Optional, Dict, Any
from pydantic import BaseModel, Field, root_validator


class GatewayRequest(BaseModel):
    payload_type: str = Field(..., description="text or file")
    text: Optional[str] = None
    batch_id: Optional[str] = None
    task: Optional[str] = None
    request_id: Optional[str] = None
    user_id: Optional[str] = None
    user_name: Optional[str] = None

    extra_payload: Dict[str, Any] = Field(default_factory=dict)

    @root_validator(pre=True)
    def validate_payload(cls, values):
        payload_type = values.get("payload_type")

        if payload_type == "text" and not values.get("text"):
            raise ValueError("text is mandatory when payload_type is 'text'")

        if payload_type not in ("text", "file"):
            raise ValueError("payload_type must be 'text' or 'file'")

        known_keys = {
            "payload_type", "text", "batch_id", "task",
            "request_id", "user_id", "user_name"
        }

        extra = {k: v for k, v in values.items() if k not in known_keys}
        values["extra_payload"] = extra

        return values
