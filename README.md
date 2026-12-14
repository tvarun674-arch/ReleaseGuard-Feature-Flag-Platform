# ReleaseGuard-Feature-Flag-Platform


Roll out features to stable user cohorts with environment isolation, versioned configuration, an emergency stop and auditable rollback.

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
