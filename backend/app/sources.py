"""Collapse repeated source pages before they reach the chat window.

Retrieval returns several chunks from the same document, so the same page can
appear five times. The answer still uses every chunk as context; only the list
shown to the reader is trimmed, so a citation list means what it says.
"""

from __future__ import annotations


def unique_sources(sources: list[dict] | None) -> list[dict]:
    """Return one entry per (source, page), keeping the first and its order.

    Each entry is a dict with at least "source"; "page" is optional. Entries
    that are not dicts are dropped rather than crashing the reply. A missing
    or empty source name counts as "Unknown", so an entry with no name and an
    entry with a blank one are the same page instead of two.
    """
    seen = set()
    unique = []
    for entry in sources or []:
        if not isinstance(entry, dict):
            continue
        key = (_hashable(entry.get("source") or "Unknown"), _hashable(entry.get("page")))
        if key in seen:
            continue
        seen.add(key)
        unique.append(entry)
    return unique


def _hashable(value: object) -> object:
    """Return a hashable stand-in for a value, so an odd entry cannot crash."""
    try:
        hash(value)
    except TypeError:
        return repr(value)
    return value


def source_labels(sources: list[dict] | None) -> list[str]:
    """Return one short label per source, ready to show under an answer.

    A label is the file name and, when the chunk carries one, its page:
    "handbook.pdf, page 3". A missing page gives just the file name. Entries
    that are not dicts are skipped, and a missing or blank name becomes
    "Unknown", so the list lines up with `unique_sources`.
    """
    labels = []
    for entry in sources or []:
        if not isinstance(entry, dict):
            continue
        name = str(entry.get("source") or "Unknown").strip() or "Unknown"
        page = entry.get("page")
        if page is None or page == "":
            labels.append(name)
        else:
            labels.append(f"{name}, page {page}")
    return labels
