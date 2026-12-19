"""Long file names are shortened in a label without losing what tells them apart."""
import unittest

from app.sources import MAX_LABEL_NAME_CHARS, source_labels


class ShortLabelTests(unittest.TestCase):
    def test_a_short_name_is_untouched(self):
        self.assertEqual(source_labels([{"source": "handbook.pdf", "page": 3}]),
                         ["handbook.pdf, page 3"])

    def test_a_long_name_keeps_its_start_and_extension(self):
        label = source_labels([{
            "source": "a_very_long_report_name_final_version_2026.pdf",
            "page": 3,
        }])[0]

        self.assertTrue(label.startswith("a_very_long_report_name"))
        self.assertIn("...", label)
        self.assertTrue(label.endswith(".pdf, page 3"))
        self.assertLessEqual(len(label.split(", page")[0]), MAX_LABEL_NAME_CHARS)

    def test_a_long_name_without_an_extension_is_cut_at_the_limit(self):
        name = "no_extension_at_all_but_very_long_name_here_yes"
        label = source_labels([{"source": name, "page": 1}])[0]

        self.assertLessEqual(len(label.split(", page")[0]), MAX_LABEL_NAME_CHARS)
        self.assertTrue(label.startswith("no_extension_at_all"))

    def test_the_unknown_name_still_lines_up(self):
        self.assertEqual(source_labels([{}, {"source": "   "}]), ["Unknown", "Unknown"])

    def test_two_long_names_still_read_differently(self):
        first = source_labels([{"source": "quarterly_report_january_2026_final.pdf"}])[0]
        second = source_labels([{"source": "quarterly_report_february_2026_final.pdf"}])[0]

        self.assertNotEqual(first, second)


if __name__ == "__main__":
    unittest.main()
