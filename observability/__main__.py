"""Local operator commands for the release identity and dispatch gate."""
import argparse
import json

from observability import control, release


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("status", "kill", "resume"))
    operation = parser.parse_args().operation
    marker = control.marker()
    if operation == "kill":
        marker.touch(exist_ok=True)
    elif operation == "resume":
        marker.unlink(missing_ok=True)
    print(json.dumps({"release_id": release.identifier(), "automated_dispatch_paused": control.disabled()}))


if __name__ == "__main__":
    main()
