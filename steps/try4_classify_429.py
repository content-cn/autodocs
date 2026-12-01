"""Demo: two 429 errors, built here in Google's documented shape, sorted by classify_429."""

from google.genai import errors
from llm_1_typed_errors import classify_429


def error_429(quota_id, delay):
    """A ClientError like the one Gemini sends for a 429, with its details."""
    details = [{"@type": "type.googleapis.com/google.rpc.QuotaFailure",
                "violations": [{"quotaId": quota_id}]},
               {"@type": "type.googleapis.com/google.rpc.RetryInfo", "retryDelay": delay}]
    body = {"error": {"code": 429, "message": "Resource has been exhausted",
                      "status": "RESOURCE_EXHAUSTED", "details": details}}
    return errors.ClientError(429, body)


for quota_id, delay in [("GenerateRequestsPerMinutePerProjectPerModel-FreeTier", "12s"),
                        ("GenerateRequestsPerDayPerProjectPerModel-FreeTier", "55800s")]:
    result = classify_429(error_429(quota_id, delay))
    print(type(result).__name__, "·", result)
