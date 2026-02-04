import os

# Base endpoints
DOCAI_SUMMARY_API_BASE_URL = os.getenv("DOCAI_SUMMARY_API_BASE_URL", "http://localhost:5000/api/docAI/v1")
PDF_SUMMARY_BASE_URL = os.getenv("PDF_SUMMARY_BASE_URL", "http://localhost:5001")

# Timeouts
REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", "300"))

# Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")

