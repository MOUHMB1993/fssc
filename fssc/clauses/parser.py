"""Find numbered clause headings in the text of a standard and keep the text that follows them.

Only the official text is parsed. Nothing is written from memory.
"""

import re
from dataclasses import dataclass
from typing import List

# "4.1 Titre" or "2.5.10 TITLE": 1 to 4 numbered levels, then a title starting with a letter.
_HEADING = re.compile(r"^\s*(\d{1,2}(?:\.\d{1,2}){0,3})\s+([A-ZÀ-ÖØ-Þa-zà-öø-ÿ].{2,120})$")
_TOC_DOTS = re.compile(r"\.{5,}")
_PAGE_NUMBER_ONLY = re.compile(r"^\s*\d+\s*$")
BODY_EXCERPT_CHARS = 1200


@dataclass(frozen=True)
class Clause:
    number: str
    title: str
    body: str


# A number alone on its line, with at least one dot (FSSC v7 layout): "2.5.1"
_NUMBER_ONLY = re.compile(r"^\s*(\d{1,2}(?:\.\d{1,2}){1,3})\s*$")
_PAGE_OF = re.compile(r"\bof\s+\d+\s*$", re.IGNORECASE)


def _title_after(lines: List[str], index: int):
    """Title on the line(s) after a number-only line; joins a title wrapped over two lines."""
    title_index = index + 1
    while title_index < len(lines) and not lines[title_index].strip():
        title_index += 1
    if title_index >= len(lines):
        return None, index
    title = lines[title_index].strip()
    last = title_index
    if title.count("(") > title.count(")"):
        # Continue over the next non-empty line until the parentheses are closed (max 2 lines).
        for _ in range(2):
            nxt = last + 1
            while nxt < len(lines) and not lines[nxt].strip():
                nxt += 1
            if nxt >= len(lines):
                break
            title = f"{title} {lines[nxt].strip()}"
            last = nxt
            if title.count("(") <= title.count(")"):
                break
    return title, last


def find_clauses(text: str) -> List[Clause]:
    """Return the clauses in document order. Body is the text up to the next heading."""
    found = []  # (number, title, index of the heading's first line, index of its last line)
    lines = text.splitlines()
    index = 0
    while index < len(lines):
        line = lines[index]
        if _TOC_DOTS.search(line) or _PAGE_NUMBER_ONLY.match(line) or _PAGE_OF.search(line):
            index += 1
            continue
        number_only = _NUMBER_ONLY.match(line)
        if number_only:
            title, last = _title_after(lines, index)
            if title and title[0].isalpha():
                found.append((number_only.group(1), title, index, last))
                index = last + 1
                continue
        match = _HEADING.match(line)
        if match:
            found.append((match.group(1), match.group(2).strip(), index, index))
        index += 1

    clauses = []
    for position, (number, title, _start, last) in enumerate(found):
        end = found[position + 1][2] if position + 1 < len(found) else len(lines)
        body_lines = [ln.strip() for ln in lines[last + 1:end] if ln.strip()]
        body = " ".join(body_lines)[:BODY_EXCERPT_CHARS]
        clauses.append(Clause(number=number, title=title, body=body))
    return clauses


def _norm(text: str) -> str:
    return " ".join(text.replace("’", "'").split()).lower()


def locate_bodies(lines, items):
    """Find each (number, title) in body lines, in order; return number -> (page, body text).

    lines: list of (page, text). items: list of (number, title) in document order.
    A title is matched by its normalized start, so titles without printed numbers still match.
    """
    positions = []
    cursor = 0
    normalized = [_norm(text) for _, text in lines]
    for number, title in items:
        full = _norm(title)
        candidates = [f"{number} {full}", full]  # "5 Leadership" first, then "Leadership"
        hit = None
        for key in candidates:
            for i in range(cursor, len(lines)):
                if normalized[i] == key:
                    hit = i
                    break
            if hit is not None:
                break
        if hit is None:
            key = full[:40]  # wrapped title: match its beginning
            for i in range(cursor, len(lines)):
                if normalized[i].startswith(key):
                    hit = i
                    break
        if hit is not None:
            positions.append((number, hit))
            cursor = hit + 1
    result = {}
    for k, (number, start) in enumerate(positions):
        end = positions[k + 1][1] if k + 1 < len(positions) else len(lines)
        body = " ".join(t.strip() for _, t in lines[start + 1:end] if t.strip())
        result[number] = (lines[start][0], body[:BODY_EXCERPT_CHARS])
    return result
