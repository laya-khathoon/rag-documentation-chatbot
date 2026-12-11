"""The source list shown with an answer: one entry per page, first order kept."""
import unittest

from app.sources import unique_sources


def source(name, page, text="chunk"):
    return {"source": name, "page": page, "text": text}


class UniqueSourcesTests(unittest.TestCase):
    def test_repeated_pages_are_collapsed(self):
        trimmed = unique_sources([source("a.pdf", 3), source("a.pdf", 3)])
        self.assertEqual(len(trimmed), 1)

    def test_the_first_entry_is_the_one_kept(self):
        trimmed = unique_sources([source("a.pdf", 3, "first"),
                                  source("a.pdf", 3, "second")])
        self.assertEqual(trimmed[0]["text"], "first")

    def test_different_pages_of_one_file_are_kept(self):
        trimmed = unique_sources([source("a.pdf", 1), source("a.pdf", 2)])
        self.assertEqual([item["page"] for item in trimmed], [1, 2])

    def test_same_page_number_in_two_files_is_kept(self):
        trimmed = unique_sources([source("a.pdf", 1), source("b.pdf", 1)])
        self.assertEqual(len(trimmed), 2)

    def test_order_is_kept(self):
        trimmed = unique_sources([source("b.pdf", 2), source("a.pdf", 1),
                                  source("b.pdf", 2)])
        self.assertEqual([item["source"] for item in trimmed], ["b.pdf", "a.pdf"])

    def test_a_missing_page_still_counts_as_one_source(self):
        trimmed = unique_sources([{"source": "a.pdf"}, {"source": "a.pdf"}])
        self.assertEqual(len(trimmed), 1)

    def test_entries_without_a_source_are_grouped_as_unknown(self):
        trimmed = unique_sources([{"page": 1}, {"page": 1}])
        self.assertEqual(len(trimmed), 1)

    def test_odd_entries_are_dropped_not_fatal(self):
        trimmed = unique_sources([None, "text", source("a.pdf", 1)])
        self.assertEqual(len(trimmed), 1)

    def test_empty_input_gives_an_empty_list(self):
        self.assertEqual(unique_sources([]), [])
        self.assertEqual(unique_sources(None), [])

    def test_a_page_that_cannot_be_hashed_is_still_collapsed(self):
        trimmed = unique_sources([source("a.pdf", [1, 2]), source("a.pdf", [1, 2])])
        self.assertEqual(len(trimmed), 1)

    def test_a_source_that_cannot_be_hashed_does_not_crash(self):
        trimmed = unique_sources([{"source": ["a.pdf"], "page": 1},
                                  {"source": ["a.pdf"], "page": 1}])
        self.assertEqual(len(trimmed), 1)
