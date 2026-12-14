# ReleaseGuard-Feature-Flag-Platform


Roll out features to stable user cohorts with environment isolation, versioned configuration, an emergency stop and auditable rollback.

## Feature rollouts

Choose publish, stop, evaluate or rollback. Set expected to the current revision for edits. For rollback, use value as the target revision.

Start with Python 3.11 or later. No third-party packages are required.

```sh
python server.py
```

Open [the dashboard](http://127.0.0.1:8080) and select **Apply operation**. Set PORT to run multiple projects on separate ports. Each submission calls the same API as this example.

```sh
curl -X POST http://127.0.0.1:8080/api/run -H 'Content-Type: application/json' -d '{"action": "publish", "environment": "staging", "feature": "smart-search", "user": "maya", "value": "25", "actor": "operator", "expected": "0"}'
```

All fields are required strings. Invalid bodies return 400, oversized requests 413, unsupported media types 415 and operation validation errors 422. GET /health checks liveness. GET /metrics reports process-local operation counts and last latency, including queue time. Rejected counts cover operation failures after parsing.

## Container and verification

```sh
docker build -t releaseguard .
docker run --rm -p 127.0.0.1:8080:8080 -v releaseguard-data:/data releaseguard
python -m unittest -v
python -m doctest -v examples.txt
```

The container runs as UID 10001. CI runs both suites, builds the image and checks its HTTP endpoint. Integration tests use a temporary working directory.

## Operating limits

This single-process console serializes operations. Keep the unauthenticated interface on localhost and use synthetic data. Add identity, access controls and a production HTTP server before exposing it to other users. Runtime changes reset on restart.

## Run the examples and tests

Python 3.11+ with the standard library. From the repository root run

```sh
python -m doctest -v examples.txt
```

## Example session

```pycon
>>> from flags import *
>>> f = Flags()
>>> f.publish("prod", "search", Rule(0, allow=("tester",)), "Dev", 0)
1
>>> f.enabled("prod", "search", "tester")
True
>>> f.enabled("dev", "search", "tester")
False
>>> f.publish("prod", "search", Rule(100, True), "Ops", 1)
2
>>> f.enabled("prod", "search", "tester")
False
>>> f.rollback("prod", "search", 1, "Ops", 2)
3
>>> f.publish("prod", "search", Rule(50), "Dev", 2)
Traceback (most recent call last):
...
ValueError: Version conflict
```

## Design and limits

In-memory configuration resets on restart. Rollbacks append a revision. The emergency stop takes precedence over the allowlist. Use a trusted control plane for edits.

This standalone engineering demo runs without a Salesforce org.
