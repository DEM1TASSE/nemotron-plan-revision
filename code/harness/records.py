"""Read and atomically save trace and task records."""

import json


def save(p, d):
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
    tmp.replace(p)


def read(p):
    return json.loads(p.read_text())
