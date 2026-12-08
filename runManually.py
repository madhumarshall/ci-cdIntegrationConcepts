#!/usr/bin/env python3
"""Terminal CI/CD, cloud, Java, Python, AI and interview-prep academy."""
from __future__ import annotations

import argparse
import os
import shutil
import sys
import textwrap
import re
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from academy_tools import ProgressStore, copy_text
from catalog import CicdCatalog, TRACKS, Topic
from latest_updates import print_updates
from updates import update_checker

BACK = "__back__"
NEXT = "__next__"
PREVIOUS = "__previous__"
QUIT = "__quit__"
COLORS = {
    "reset": "\033[0m",
    "bold": "\033[1m",
    "cyan": "\033[96m",
    "green": "\033[92m",
    "yellow": "\033[93m",
    "red": "\033[91m",
    "magenta": "\033[95m",
}
USE_COLOR = sys.stdout.isatty() and os.environ.get("TERM") != "dumb" and "NO_COLOR" not in os.environ


def paint(text: str, *styles: str) -> str:
    if not USE_COLOR:
        return text
    return "".join(COLORS[style] for style in styles) + text + COLORS["reset"]


def heading(title: str) -> None:
    rule = "=" * min(104, max(60, len(title) + 12))
    print("\n" + paint(rule, "cyan"))
    print(paint(title, "cyan", "bold"))
    print(paint(rule, "cyan"))


def paragraph(text: str, *, indent: int = 4) -> None:
    width = max(58, min(shutil.get_terminal_size((100, 30)).columns - indent, 112))
    for line in text.splitlines() or [""]:
        if not line:
            print()
            continue
        print(
            textwrap.fill(
                line,
                width=width,
                initial_indent=" " * indent,
                subsequent_indent=" " * indent,
            )
        )


def section(title: str, text: str, color: str = "cyan") -> None:
    print()
    print(paint(title, color, "bold"))
    paragraph(text)


def first_sentence(text: str) -> str:
    match = re.search(r"^(.+?[.!?])(?:\s|$)", text.strip())
    return match.group(1) if match else text.strip()


def menu(title: str, items: list[tuple[str, Any]], *, back: bool = True) -> Any:
    heading(title)
    for index, (label, _) in enumerate(items, 1):
        print(f"{paint(str(index), 'green', 'bold')}. {label}")
    if back:
        print(f"{paint('B', 'yellow', 'bold')}. Back")
    print(f"{paint('Q', 'red', 'bold')}. Quit")
    while True:
        try:
            selected = input(paint("Select: ", "bold")).strip()
        except (EOFError, KeyboardInterrupt):
            return QUIT
        if selected.lower() in {"q", "quit", "0"}:
            return QUIT
        if back and selected.lower() in {"b", "back"}:
            return BACK
        if selected.isdigit() and 1 <= int(selected) <= len(items):
            return items[int(selected) - 1][1]
        print(paint("Choose a listed number, B or Q.", "yellow"))


class CicdApp:
    def __init__(self) -> None:
        self.catalog = CicdCatalog()
        self.progress = ProgressStore(ROOT)
        self.updates = update_checker(ROOT)

    def lesson(self, topic: Topic) -> None:
        heading(topic.title)
        paragraph(f"{TRACKS[topic.track]['title']} | {topic.group} | {topic.level}", indent=0)
        print()
        print(paint("QUICK VIEW", "magenta", "bold"))
        paragraph("WHAT: " + first_sentence(topic.concept), indent=4)
        paragraph("WHY / HOW: " + first_sentence(topic.usage), indent=4)
        paragraph(
            "WHERE IT FITS: "
            + f"{TRACKS[topic.track]['title']} -> {topic.group}",
            indent=4,
        )
        paragraph("AVOID: " + first_sentence(topic.caution), indent=4)
        section("01  CONCEPT", topic.concept)
        section("02  HOW IT IS USED", topic.usage, "green")
        section("03  PRODUCTION CAUTION", topic.caution, "yellow")
        section("04  INTERVIEW ANSWER / ANGLE", topic.interview, "magenta")
        section("05  OFFICIAL REFERENCE", topic.source)
        print()
        print(paint("06  PIPELINE / CLI / IAC EXAMPLE", "cyan", "bold"))
        for index, line in enumerate(topic.example.splitlines(), 1):
            print(f"    {index:>3} | {line}")
        if topic.commands:
            print()
            print(paint("07  COPYABLE COMMANDS", "cyan", "bold"))
            for command in topic.commands:
                print(f"    $ {command}")

    def self_review(self, topic: Topic) -> None:
        heading(f"Self-review: {topic.title}")
        print("Rate your ability to explain and implement this topic from 1 to 5.")
        while True:
            try:
                selected = input("Rating [1-5]: ").strip()
            except (EOFError, KeyboardInterrupt):
                return
            if selected.isdigit() and 1 <= int(selected) <= 5:
                self.progress.mark_reviewed(topic.track, topic.id, int(selected))
                print("Review recorded.")
                return
            print("Enter a number from 1 through 5.")

    def topic_screen(self, topic: Topic) -> str:
        self.lesson(topic)
        print()
        print(
            paint(
                "[C] Copy  [K] Commands  [R] Interview review  "
                "[S] Studied  [P] Previous  [N] Next  [B] Back  [Q] Quit",
                "bold",
            )
        )
        while True:
            try:
                action = input(paint("Action [c/k/r/s/p/n/b/q]: ", "bold")).strip().lower()
            except (EOFError, KeyboardInterrupt):
                return QUIT
            if action == "q":
                return QUIT
            if action == "b":
                return BACK
            if action == "p":
                return PREVIOUS
            if action == "n":
                return NEXT
            if action == "c":
                print(copy_text(topic.example)["message"])
            elif action == "k":
                print(copy_text("\n".join(topic.commands) or topic.example)["message"])
            elif action == "r":
                self.self_review(topic)
            elif action == "s":
                self.progress.mark_studied(topic.track, topic.id)
                print(paint("Progress recorded.", "green"))
            else:
                print("Use c, k, r, s, p, n, b or q.")

    def group_screen(self, track: str, group: str) -> str:
        topics = self.catalog.topics(track, group)
        index = 0
        while True:
            action = self.topic_screen(topics[index])
            if action in {BACK, QUIT}:
                return action
            if action == NEXT:
                if index + 1 < len(topics):
                    index += 1
                else:
                    print(paint("Reached the last topic in this group.", "green"))
                    return BACK
            elif action == PREVIOUS:
                if index > 0:
                    index -= 1
                else:
                    print(paint("This is the first topic in this group.", "yellow"))

    def track_screen(self, track: str) -> str:
        metadata = TRACKS[track]
        while True:
            groups = self.catalog.groups(track)
            selected = menu(
                metadata["title"],
                [(f"{group} ({len(self.catalog.topics(track, group))})", group) for group in groups],
            )
            if selected in {BACK, QUIT}:
                return selected
            result = self.group_screen(track, selected)
            if result == QUIT:
                return QUIT

    def search(self) -> str:
        try:
            query = input(paint("Search all CI/CD and interview topics: ", "bold")).strip()
        except (EOFError, KeyboardInterrupt):
            return QUIT
        matches = self.catalog.search(query)
        if not matches:
            print(paint("No matching topic.", "yellow"))
            return BACK
        selected = menu(
            f"Search: {query}",
            [
                (f"{TRACKS[item.track]['title']} | {item.group} | {item.title}", item)
                for item in matches[:150]
            ],
        )
        return self.topic_screen(selected) if isinstance(selected, Topic) else selected

    def interview_menu(self) -> str:
        return self.track_screen("interview")

    def latest_updates(self, refresh: bool = True) -> None:
        print_updates("Latest Updates - CI/CD official documentation and release sources", self.updates.check() if refresh else self.updates.snapshot())

    def start(self) -> int:
        while True:
            selected = menu(
                "CI/CD Engineering Academy",
                [
                    (f"{metadata['title']} - {metadata['summary']}", track)
                    for track, metadata in TRACKS.items()
                    if track != "interview"
                ]
                + [
                    ("Interview preparation - questions, answers, traps and self-review", "interview"),
                    ("Search all topics", "search"),
                    ("Latest Updates", "latest"),
                ],
                back=False,
            )
            if selected == QUIT:
                return 0
            if selected == "search":
                if self.search() == QUIT:
                    return 0
            elif selected == "latest":
                self.latest_updates(refresh=True)
            elif selected == "interview":
                if self.interview_menu() == QUIT:
                    return 0
            elif self.track_screen(selected) == QUIT:
                return 0


def arguments() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="CI/CD engineering and interview academy")
    parser.add_argument("--track", choices=tuple(TRACKS))
    parser.add_argument("--topic")
    parser.add_argument("--list", action="store_true")
    parser.add_argument("--show", action="store_true")
    parser.add_argument("--copy", action="store_true")
    parser.add_argument("--copy-commands", action="store_true")
    parser.add_argument("--progress", action="store_true")
    parser.add_argument("--latest", action="store_true", help="check bounded official documentation/release URLs")
    parser.add_argument("--latest-cache", action="store_true", help="show cached/bundled update metadata without network access")
    return parser


def main() -> int:
    args = arguments().parse_args()
    app = CicdApp()
    if args.latest or args.latest_cache:
        app.latest_updates(refresh=args.latest)
        return 0
    if args.progress:
        print(app.progress.status())
        return 0
    if args.list:
        if not args.track:
            print("--list requires --track", file=sys.stderr)
            return 2
        for group in app.catalog.groups(args.track):
            print(f"\n{group}")
            for topic in app.catalog.topics(args.track, group):
                print(f"  {topic.id}: {topic.title} [{topic.level}]")
        return 0
    if args.topic:
        if not args.track:
            print("--topic requires --track", file=sys.stderr)
            return 2
        topic = app.catalog.get(args.track, args.topic)
        if args.show:
            app.lesson(topic)
        elif args.copy:
            print(copy_text(topic.example)["message"])
        elif args.copy_commands:
            print(copy_text("\n".join(topic.commands) or topic.example)["message"])
        else:
            app.lesson(topic)
        return 0
    return app.start()


if __name__ == "__main__":
    raise SystemExit(main())
