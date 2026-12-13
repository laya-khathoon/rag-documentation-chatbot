"""A missing, blank or None source name all mean the same unknown document."""
import unittest

from app.sources import unique_sources


class UnknownSourceTests(unittest.TestCase):
    def test_a_missing_name_and_a_none_name_are_one_entry(self):
        trimmed = unique_sources([{"page": 1}, {"source": None, "page": 1}])
        self.assertEqual(len(trimmed), 1)

    def test_a_blank_name_matches_a_missing_one(self):
        trimmed = unique_sources([{"page": 2}, {"source": "", "page": 2}])
        self.assertEqual(len(trimmed), 1)

    def test_a_named_source_is_still_its_own_entry(self):
        trimmed = unique_sources([{"page": 1}, {"source": "a.pdf", "page": 1}])
        self.assertEqual(len(trimmed), 2)

    def test_the_first_entry_is_still_the_one_kept(self):
        trimmed = unique_sources([{"page": 1, "text": "first"},
                                  {"source": None, "page": 1, "text": "second"}])
        self.assertEqual(trimmed[0]["text"], "first")
