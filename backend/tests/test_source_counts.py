"""How many passages each document contributed to an answer."""
import unittest

from app.sources import source_counts


def source(name, page=None):
    return {"source": name, "page": page}


class SourceCountsTests(unittest.TestCase):
    def test_the_busiest_document_comes_first(self):
        counts = source_counts([source("a.pdf", 1), source("b.pdf", 1),
                                source("a.pdf", 2), source("a.pdf", 3)])
        self.assertEqual(counts, [{"source": "a.pdf", "passages": 3},
                                  {"source": "b.pdf", "passages": 1}])

    def test_each_page_of_one_document_counts_once(self):
        counts = source_counts([source("a.pdf", 1), source("a.pdf", 1)])
        self.assertEqual(counts, [{"source": "a.pdf", "passages": 2}])

    def test_a_tie_is_broken_by_name(self):
        counts = source_counts([source("z.pdf"), source("a.pdf")])
        self.assertEqual([c["source"] for c in counts], ["a.pdf", "z.pdf"])

    def test_a_blank_name_counts_as_unknown(self):
        counts = source_counts([{"source": "  "}, {}])
        self.assertEqual(counts, [{"source": "Unknown", "passages": 2}])

    def test_entries_that_are_not_dicts_are_skipped(self):
        self.assertEqual(source_counts(["a.pdf", None, 7]), [])

    def test_no_sources_is_an_empty_list(self):
        self.assertEqual(source_counts(None), [])


if __name__ == "__main__":
    unittest.main()
