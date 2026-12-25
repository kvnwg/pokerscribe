"""What is parked, what it waits for, and what is ready but has nobody working on it.

Why: on 25 December 2026 the step with the most to win (search on every street) was free to start from the morning on, because the file it
waited for had passed its exam. The page that said "waits for the new base file" didn't ring, and nobody saw it for a day. This list rings.

    python3 tools/waiting.py                    the whole list, in plain words
    python3 tools/waiting.py --short            only what needs somebody now; prints nothing if all is well
    python3 tools/waiting.py happened EVENT     something came true today: writes it down and says what it frees

The list is docs/research/waiting.json. "events" are the things that others wait for, each with the day it came true or null. "items" are the
pieces of work: what, how much is in it ("big", "middle", "small") and where the figure comes from, the events it waits for, its state
("running", "waiting", "done", "dropped"), who is on it, and the day on which to look again even if nothing happened.
Standard library only."""
import datetime
import json
import os
import sys

LIST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs", "research", "waiting.json")
STATES = ("running", "waiting", "done", "dropped")
WORTH = ("big", "middle", "small")


def load(path: str = LIST) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def faults(data: dict) -> list:
    """What is wrong with the list itself: an item that nothing can ever wake is the very mistake it is there to stop."""
    out, names = [], set()
    for item in data["items"]:
        name = item.get("name", "?")
        out += [f"{name}: twice"] if name in names else []
        names.add(name)
        out += [f"{name}: no {key}" for key in ("what", "figure", "where") if not item.get(key)]
        out += [f"{name}: state {item.get('state')}"] if item.get("state") not in STATES else []
        out += [f"{name}: worth {item.get('worth')}"] if item.get("worth") not in WORTH else []
        out += [f"{name}: waits for {event}, which isn't in the list" for event in item.get("waits_for", []) if event not in data["events"]]
        if item.get("state") == "running" and not item.get("who"):
            out.append(f"{name}: running, but by whom?")
        if item.get("state") == "waiting" and not (item.get("waits_for") or item.get("look_again")):
            out.append(f"{name}: waits for nothing and has no day to look again, so nothing will ever wake it")
        if item.get("look_again"):
            datetime.date.fromisoformat(item["look_again"])
    for event, about in data["events"].items():
        if about["happened"]:
            datetime.date.fromisoformat(about["happened"])
    return out


def by_worth(items) -> list:
    return sorted(items, key=lambda item: WORTH.index(item["worth"]))


def ready(data: dict) -> list:
    """Everything it waited for has come true, and nobody is on it."""
    return by_worth(item for item in data["items"] if item["state"] == "waiting" and item.get("waits_for")
                    and all(data["events"][event]["happened"] for event in item["waits_for"]))


def due(data: dict, today: datetime.date) -> list:
    """The day to look again has come."""
    first = {item["name"] for item in ready(data)}
    return by_worth(item for item in data["items"] if item["state"] == "waiting" and item["name"] not in first
                    and item.get("look_again") and datetime.date.fromisoformat(item["look_again"]) <= today)


def happened(data: dict, event: str, today: datetime.date) -> list:
    """Marks an event and returns what it frees."""
    if event not in data["events"]:
        raise SystemExit(f"no event {event}. There are: {', '.join(data['events'])}")
    before = {item["name"] for item in ready(data)}
    data["events"][event]["happened"] = data["events"][event]["happened"] or today.isoformat()
    return [item for item in ready(data) if item["name"] not in before]


def line(data: dict, item: dict) -> str:
    open_ = [data["events"][event]["what"] for event in item.get("waits_for", []) if not data["events"][event]["happened"]]
    tail = f" On it: {item['who']}." if item["state"] == "running" else f" Waits for: {'; '.join(open_)}." if open_ else ""
    return f"- [{item['worth']}] {item['name']}: {item['what']} ({item['figure']}).{tail} {item['where']}"


def page(data: dict, today: datetime.date, short: bool = False) -> str:
    parts = [("READY, AND NOBODY IS ON IT", ready(data)), ("LOOK AGAIN TODAY", due(data, today))]
    if not short:
        seen = {item["name"] for _, items in parts for item in items}
        parts.append(("BEING WORKED ON", by_worth(item for item in data["items"] if item["state"] == "running")))
        parts.append(("WAITING", by_worth(item for item in data["items"] if item["state"] == "waiting" and item["name"] not in seen)))
    return "\n\n".join("\n".join([title] + [line(data, item) for item in items]) for title, items in parts if items)


def main(args: list) -> int:
    data, today = load(), datetime.date.today()
    if args[:1] == ["happened"] and len(args) == 2:
        freed = happened(data, args[1], today)
        with open(LIST, "w", encoding="utf-8") as f:
            f.write(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
        print("\n".join(["It frees:"] + [line(data, item) for item in freed]) if freed else "It frees nothing by itself.")
        return 0
    if args not in ([], ["--short"]):
        raise SystemExit(__doc__)
    wrong = faults(data)
    text = "\n\n".join(part for part in ("\n".join(["WRONG IN THE LIST"] + wrong) if wrong else "", page(data, today, bool(args))) if part)
    if text:
        print(text)
    return 1 if wrong or ready(data) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
