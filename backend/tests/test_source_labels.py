"""The short labels shown under an answer, one per source."""
import unittest

from app.sources import source_labels


def source(name, page=None):
    return {"source": name, "page": page}


class SourceLabelsTests(unittest.TestCase):
    def test_a_page_becomes_part_of_the_label(self):
        self.assertEqual(source_labels([source("handbook.pdf", 3)]),
                         ["handbook.pdf, page 3"])

    def test_a_source_without_a_page_is_just_the_name(self):
        self.assertEqual(source_labels([source("notes.pdf")]), ["notes.pdf"])

    def test_order_is_kept(self):
        labels = source_labels([source("b.pdf", 2), source("a.pdf", 1)])
        self.assertEqual(labels, ["b.pdf, page 2", "a.pdf, page 1"])

    def test_a_blank_name_becomes_unknown(self):
        self.assertEqual(source_labels([{"source": "  ", "page": 1}]),
                         ["Unknown, page 1"])

    def test_a_zero_page_is_shown_not_dropped(self):
        self.assertEqual(source_labels([source("a.pdf", 0)]), ["a.pdf, page 0"])

    def test_odd_entries_are_skipped(self):
        self.assertEqual(source_labels([None, "a.pdf", source("a.pdf", 1)]),
                         ["a.pdf, page 1"])

    def test_no_sources_gives_an_empty_list(self):
        self.assertEqual(source_labels(None), [])
        self.assertEqual(source_labels([]), [])
