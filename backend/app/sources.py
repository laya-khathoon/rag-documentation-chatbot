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


MAX_LABEL_NAME_CHARS = 40


def _short_name(name: str) -> str:
    """Keep the start and the extension of a long file name.

    A fifty-character upload name turns a citation chip into a wall of text.
    The start and the extension are what tell two files apart, so the middle is
    what goes: "a_very_long_report_name_fi...pdf".
    """
    if len(name) <= MAX_LABEL_NAME_CHARS:
        return name
    stem, dot, extension = name.rpartition(".")
    if not dot or not stem or len(extension) > 8:
        return name[:MAX_LABEL_NAME_CHARS - 3].rstrip() + "..."
    keep = MAX_LABEL_NAME_CHARS - 3 - len(extension) - 1
    if keep < 1:
        return name[:MAX_LABEL_NAME_CHARS - 3].rstrip() + "..."
    return stem[:keep].rstrip() + "..." + extension


def source_labels(sources: list[dict] | None) -> list[str]:
    """Return one short label per source, ready to show under an answer.

    A label is the file name and, when the chunk carries one, its page:
    "handbook.pdf, page 3". A missing page gives just the file name. A name
    longer than 40 characters keeps its start and its extension, so a chip
    stays readable. Entries that are not dicts are skipped, and a missing or
    blank name becomes "Unknown", so the list lines up with `unique_sources`.
    """
    labels = []
    for entry in sources or []:
        if not isinstance(entry, dict):
            continue
        name = str(entry.get("source") or "Unknown").strip() or "Unknown"
        name = _short_name(name)
        page = entry.get("page")
        if page is None or page == "":
            labels.append(name)
        else:
            labels.append(f"{name}, page {page}")
    return labels


def source_counts(sources: list[dict] | None) -> list[dict]:
    """Count how many passages each document contributed, most first.

    The chat list answers "where did this come from"; this answers "which
    document did most of the work", which is what a reader asks when an answer
    leans on one file. Each entry is {"source": name, "passages": n}, sorted by
    count and then by name so the same reply always prints the same order.
    Entries that are not dicts are skipped, and a missing or blank name counts
    as "Unknown", the same way `unique_sources` treats it.
    """
    counts: dict[str, int] = {}
    for entry in sources or []:
        if not isinstance(entry, dict):
            continue
        name = str(entry.get("source") or "Unknown").strip() or "Unknown"
        counts[name] = counts.get(name, 0) + 1
    return [
        {"source": name, "passages": count}
        for name, count in sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    ]
