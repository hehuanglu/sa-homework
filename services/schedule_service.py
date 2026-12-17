from collections import defaultdict
from common import consume

courses = defaultdict(list)


def handle(event):
    courses[event["student"]].append(event["course"])
    print(f"[{event['id']}] TKB {event['student']}: {', '.join(courses[event['student']])}", flush=True)


if __name__ == "__main__":
    consume("schedule", handle)
