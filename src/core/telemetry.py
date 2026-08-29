from prometheus_client import Counter, Histogram

# Metrics for API and Worker
REQUEST_COUNT = Counter(
    "api_request_count_total",
    "Total count of requests by endpoint and method",
    ["method", "endpoint", "http_status"]
)

REQUEST_LATENCY = Histogram(
    "api_request_latency_seconds",
    "Request latency in seconds",
    ["method", "endpoint"]
)

DOCUMENT_PROCESS_COUNT = Counter(
    "document_process_total",
    "Total number of documents processed",
    ["status"] # e.g. success, failure
)

INFERENCE_LATENCY = Histogram(
    "inference_latency_seconds",
    "Time taken for VLM inference",
    ["model_name"]
)
