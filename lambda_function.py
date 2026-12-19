import base64
import json


def calculate(a: float, b: float, op: str) -> float:
    """Perform basic arithmetic for the serverless calculator."""
    if not isinstance(op, str):
        raise ValueError(f"Unsupported operation: {op}")

    operation = op.strip().lower()
    if operation == "add":
        return a + b
    if operation in ("sub", "subtract"):
        return a - b
    if operation in ("mul", "multiply"):
        return a * b
    if operation in ("div", "divide"):
        if b == 0:
            raise ValueError("Cannot divide by zero")
        return a / b
    raise ValueError(f"Unsupported operation: {op}")


def _json_response(status_code: int, payload: dict) -> dict:
    """Build an API Gateway proxy-compatible JSON response."""
    return {
        "statusCode": status_code,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(payload),
    }


def _extract_params(event: dict) -> dict:
    """Extract calculation parameters from query, JSON body, or path parameters."""
    query_params = event.get("queryStringParameters")
    if isinstance(query_params, dict) and query_params:
        return query_params

    body = event.get("body")
    if body is not None and body != "":
        if isinstance(body, dict):
            return body
        if isinstance(body, str):
            raw = base64.b64decode(body).decode("utf-8") if event.get("isBase64Encoded") else body
            parsed = json.loads(raw)
            if not isinstance(parsed, dict):
                raise ValueError("JSON body must be an object")
            return parsed
        raise ValueError("Invalid request body")

    path_params = event.get("pathParameters")
    if isinstance(path_params, dict) and path_params:
        return path_params

    return {}


def lambda_handler(event, context):
    """Handle AWS API Gateway GET (query/path) and POST (JSON body) calculator requests."""
    if not isinstance(event, dict):
        return _json_response(400, {"error": "Invalid event payload"})

    try:
        params = _extract_params(event)
    except (json.JSONDecodeError, ValueError, UnicodeDecodeError) as exc:
        return _json_response(400, {"error": f"Invalid JSON body: {exc}"})

    raw_a = params.get("a")
    raw_b = params.get("b")
    op = params.get("op")

    if raw_a is None or raw_b is None or op is None or (isinstance(op, str) and not op.strip()):
        return _json_response(400, {"error": "Missing required parameters: a, b, and op"})

    if isinstance(raw_a, bool) or isinstance(raw_b, bool):
        return _json_response(400, {"error": "Parameters 'a' and 'b' must be numeric"})

    try:
        a = float(raw_a)
        b = float(raw_b)
    except (TypeError, ValueError):
        return _json_response(400, {"error": "Parameters 'a' and 'b' must be valid numbers"})

    try:
        result = calculate(a, b, op)
    except ValueError as exc:
        return _json_response(400, {"error": str(exc)})

    return _json_response(200, {"a": a, "b": b, "op": op, "result": result})
