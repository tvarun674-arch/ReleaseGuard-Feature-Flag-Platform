"""Feature rollouts|Apply operation|Choose publish, stop, evaluate or rollback. Set expected to the current revision for edits. For rollback, use value as the target revision."""
from flags import Flags, Rule

DEFAULTS = dict(action="publish", environment="staging", feature="smart-search",
                user="maya", value="25", actor="operator", expected="0")
flags = Flags()


def execute(action, environment, feature, user, value, actor, expected):
    key = (environment, feature)
    if action in ("publish", "stop"):
        flags.publish(*key, Rule(int(value), action == "stop"), actor, int(expected))
    elif action == "rollback":
        flags.rollback(*key, int(value), actor, int(expected))
    elif action != "evaluate":
        raise ValueError("Unknown operation")
    entries = flags.history(*key)
    return dict(enabled=flags.enabled(*key, user), revision=len(entries),
                recent=[dict(actor=a, percent=r.percent, stopped=r.stopped)
                        for a, r in entries[-5:]])
