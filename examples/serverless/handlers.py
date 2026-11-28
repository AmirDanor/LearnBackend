"""Your serverless code: plain functions (event, context) -> response. Same shape as AWS Lambda.

Rules of thumb shown here:
  * expensive setup goes OUTSIDE the handler (runs once per container, reused on warm calls)
  * the handler itself is STATELESS - anything that must survive goes to a database/queue
  * business logic lives in a normal function, so it is testable without any cloud
"""
import json

INIT_CALLS = {"count": 0}


def _expensive_init() -> dict:
    INIT_CALLS["count"] += 1  # imagine: open DB pool, load ML model, read secrets
    return {"tax_rate": 0.17}


CONFIG = _expensive_init()  # module level => once per cold start


def price_with_tax(cents: int) -> int:  # pure business logic
    return round(cents * (1 + CONFIG["tax_rate"]))


def handler(event: dict, context: object = None) -> dict:  # thin adapter around the logic
    try:
        body = json.loads(event["body"])
        return {"statusCode": 200, "body": json.dumps({"total_cents": price_with_tax(body["cents"])})}
    except (KeyError, ValueError):
        return {"statusCode": 400, "body": json.dumps({"error": "bad request"})}
