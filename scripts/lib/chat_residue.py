"""chat_residue gate (see decisions/DEC-002-chat-residue-gate.md).

Reports text that a pasted chatbot answer leaves behind:

  * artefact (fail, any UTF-8 text file): tracking parameters, citation
    tokens, template slots and unfilled dates
  * placeholder (warn, prose files only): a square-bracket slot such as
    one asking for a name, outside code and markdown link syntax

The rules are rendered in catalogue/chat_residue.md. The patterns are
adapted from scripts/lint.py in the humanizer project (MIT, copyright
2026 Emmanuel Benami), narrowed to cut false positives on code.

The skipped directories match voice_lint, so the pages that document
the tokens do not fail the gate. Point --path at one of them to scan it.
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Iterable

from gates import Finding
from voice_lint import SKIP_DIR_NAMES

PROSE_EXTENSIONS: frozenset[str] = frozenset({".md", ".mdx", ".txt", ".html"})

# The split string literals keep this file from matching its own rules.
_ARTEFACT_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(
        r"utm_source=(?:chatgpt(?:\.com)?|openai|copilot(?:\.com)?)"
        r"|referrer=grok\.com"
        r"|oai" r"cite"
        r"|contentReference\["
        r"|\bturn\d+(?:search|news|view|fetch)\d+\b"
        r"|\b(?:19|20)\d\d-xx-xx\b",
        re.IGNORECASE,
    ),
    # Case-sensitive, and only as the whole content of a pair: bare
    # identifiers and enum values with the same prefix are ordinary code.
    re.compile(r"\[INSERT_[A-Z_]+\]|\{INSERT_[A-Z_]+\}|<INSERT_[A-Z_]+>"),
)

_PLACEHOLDER = re.compile(
    r"(?<![!\]])"
    r"\[(?:insert|add|your|enter|name|first name|date|company|link|url|source"
    r"|todo|tbd|placeholder|client|recipient)\b[^\]\n]{0,40}\]"
    r"(?![(\[:])",
    re.IGNORECASE,
)

_FENCE = re.compile(r"^[ \t>]*(`{3,}|~{3,})(.*)$")
_CODE_SPAN = re.compile(r"(?<!`)(`+)(?!`).+?(?<!`)\1(?!`)")


def _iter_files(root: Path) -> Iterable[Path]:
    if root.is_file():
        yield root
        return
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        try:
            rel_parts = path.relative_to(root).parts
        except ValueError:
            rel_parts = path.parts
        if any(part in SKIP_DIR_NAMES for part in rel_parts[:-1]):
            continue
        yield path


def _read_text(fp: Path) -> str | None:
    """Return the file as text, or None if it is binary or unreadable."""
    try:
        data = fp.read_bytes()
        if b"\0" in data:
            return None
        return data.decode("utf-8")
    except (UnicodeDecodeError, OSError):
        return None


def _prose_lines(lines: list[str]) -> Iterable[tuple[int, str]]:
    """Yield (line number, text) with fenced blocks and code spans removed."""
    fence = ""
    for lineno, line in enumerate(lines, start=1):
        match = _FENCE.match(line)
        if fence:
            # a closing fence is the same character, at least as long, alone
            if match and match[1].startswith(fence) and not match[2].strip():
                fence = ""
            continue
        # a backtick run with more backticks after it is an inline span
        if match and not (match[1][0] == "`" and "`" in match[2]):
            fence = match[1]
            continue
        yield lineno, _CODE_SPAN.sub(" ", line)


def _relpath(fp: Path, root: Path) -> str:
    try:
        rel = fp.relative_to(root)
    except ValueError:
        rel = fp
    return str(rel).replace("\\", "/")


def run(path: Path) -> list[Finding]:
    root = path.resolve()
    findings: list[Finding] = []
    for fp in _iter_files(root):
        text = _read_text(fp)
        if text is None:
            continue
        rel = _relpath(fp, root)
        lines = text.splitlines()
        for lineno, line in enumerate(lines, start=1):
            for pattern in _ARTEFACT_PATTERNS:
                for match in pattern.finditer(line):
                    findings.append(Finding(
                        severity="fail",
                        path=rel,
                        line=lineno,
                        rule_id="chat_residue::artefact",
                        message=f"chat residue: {match[0]}",
                    ))
        if fp.suffix.lower() not in PROSE_EXTENSIONS:
            continue
        for lineno, line in _prose_lines(lines):
            for match in _PLACEHOLDER.finditer(line):
                findings.append(Finding(
                    severity="warn",
                    path=rel,
                    line=lineno,
                    rule_id="chat_residue::placeholder",
                    message=f"unfilled slot: {match[0]}",
                ))
    return findings
