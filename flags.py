"""Roll out features to stable user cohorts with environment isolation, versioned configuration, an emergency stop and auditable rollback."""

from dataclasses import dataclass
from hashlib import sha256
from threading import RLock


@dataclass(frozen=True)
class Rule:
    percent: int
    stopped: bool = False
    allow: tuple = ()


class Flags:
    def __init__(self):
        self.log = {}
        self.lock = RLock()

    def publish(self, env, name, rule, actor, expected):
        if not 0 <= rule.percent <= 100 or not actor.strip():
            raise ValueError("Invalid change")
        with self.lock:
            entries = self.log.setdefault((env, name), [])
            if len(entries) != expected:
                raise ValueError("Version conflict")
            entries.append((actor, Rule(rule.percent, rule.stopped, tuple(rule.allow))))
            return len(entries)

    def history(self, env, name):
        with self.lock:
            return tuple(self.log.get((env, name), ()))

    def rollback(self, env, name, version, actor, expected):
        history = self.history(env, name)
        if not 1 <= version <= len(history):
            raise ValueError("Unknown version")
        return self.publish(env, name, history[version-1][1], actor, expected)

    def enabled(self, env, name, user):
        history = self.history(env, name)
        if not history:
            return False
        rule = history[-1][1]
        key = repr((env, name, user)).encode()
        bucket = int(sha256(key).hexdigest(), 16) % 10000
        return not rule.stopped and (user in rule.allow or bucket < rule.percent * 100)
