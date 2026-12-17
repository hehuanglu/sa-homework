from collections import Counter
from common import consume

counts = Counter()


def handle(event):
    counts[event["course"]] += 1
    print(f"[{event['id']}] Môn {event['course']}: {counts[event['course']]} lượt đăng ký", flush=True)


if __name__ == "__main__":
    consume("statistics", handle)
