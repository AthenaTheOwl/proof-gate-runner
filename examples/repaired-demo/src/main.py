"""Read a configured file, logging each attempt and retrying one timeout."""
import argparse
import json
from pathlib import Path


def read_with_retry(read, log):
    for attempt in (1, 2):  # R-DEMO-003
        try:
            value = read()
        except OSError as exc:
            print(f"{attempt} {type(exc).__name__}", file=log, flush=True)  # R-DEMO-004
            if attempt == 2 or not isinstance(exc, TimeoutError):
                raise
        else:
            print(f"{attempt} ok", file=log, flush=True)
            return value


def main():  # R-DEMO-001
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("config", type=Path)
    parser.add_argument("audit_log", type=Path)
    args = parser.parse_args()
    config = json.loads(args.config.read_text(encoding="utf-8"))  # R-DEMO-002
    source = args.config.parent / config["input"]
    with args.audit_log.open("a", encoding="utf-8") as log:
        print(read_with_retry(lambda: source.read_text(encoding="utf-8"), log), end="")


if __name__ == "__main__":
    main()
