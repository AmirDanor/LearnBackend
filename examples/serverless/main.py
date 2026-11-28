"""A toy 'platform': proves handlers work with zero cloud, and shows cold vs warm starts."""
import importlib
import json

import handlers


def invoke(event: dict) -> dict:
    return handlers.handler(event)


assert invoke({"body": json.dumps({"cents": 1000})})["statusCode"] == 200
assert json.loads(invoke({"body": json.dumps({"cents": 1000})})["body"]) == {"total_cents": 1170}
assert invoke({"body": "not json"})["statusCode"] == 400

# Two invocations so far, same container -> init ran ONCE (warm start).
assert handlers.INIT_CALLS["count"] == 1

# The platform scales out / recycles: a NEW container re-imports the module = cold start.
importlib.reload(handlers)
assert handlers.INIT_CALLS["count"] == 1  # reload reset the counter dict, init ran once in this "container"
print("serverless OK")
