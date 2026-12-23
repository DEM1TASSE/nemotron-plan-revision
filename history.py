"""Build OpenRouter histories from recorded fields."""

from bench import deepcopy, json

REASON_KEYS = ("reasoning_details", "reasoning", "reasoning_content")


def history_field(fields):
    # OpenRouter Chat Completions accepts the entire ordered array. Do not
    # duplicate it as plain text, or concatenate signatures or encrypted blocks.
    if fields.get("reasoning_details"):
        if not isinstance(fields["reasoning_details"], list):
            raise ValueError("Unexpected reasoning_details format")
        return "reasoning_details", fields["reasoning_details"]
    for key in REASON_KEYS[1:]:
        if fields.get(key):
            if not isinstance(fields[key], str):
                raise ValueError("Unexpected text reasoning format")
            return "reasoning", fields[key]
    return None, None


def request_messages(messages, turns, mode):
    """Build the wire history from the visible log and original response fields."""
    if mode not in ("preserve", "omit"):
        raise ValueError("Unknown reasoning mode")
    wire = deepcopy(messages)
    indices = [i for i, m in enumerate(wire) if m["role"] == "assistant"]
    if indices != [t["history_length"] for t in turns]:
        raise ValueError("Turn and assistant history mismatch")
    for i, turn in zip(indices, turns):
        if any(k in wire[i] for k in REASON_KEYS) or "reasoning_fields" not in turn:
            raise ValueError("Use original, unmodified checkpoints")
        key, value = history_field(turn["reasoning_fields"])
        if key != turn["history_field"]:
            raise ValueError("Incomplete reasoning checkpoint")
        if mode == "preserve" and key:
            wire[i][key] = deepcopy(value)
    return wire


def unpack(tc):
    f = tc.get("function") if isinstance(tc, dict) else None
    if not isinstance(f, dict):
        return "", None
    try:
        a = json.loads(f.get("arguments"))
    except (TypeError, ValueError):
        a = None
    return f.get("name"), a
