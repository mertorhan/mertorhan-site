from django.test import SimpleTestCase

from core.templatetags.experience_extras import split_chips


class SplitChipsTests(SimpleTestCase):
    def test_old_format_splits_on_middle_dot(self):
        self.assertEqual(split_chips("A · B · C"), ["A", "B", "C"])

    def test_new_format_splits_on_pipe_and_keeps_middle_dot(self):
        self.assertEqual(
            split_chips("A | Okur · yazar | C"),
            ["A", "Okur · yazar", "C"],
        )

    def test_empty_and_none_return_empty_list(self):
        self.assertEqual(split_chips(""), [])
        self.assertEqual(split_chips(None), [])

    def test_strips_whitespace_and_drops_empty_parts(self):
        self.assertEqual(split_chips(" A ||  B "), ["A", "B"])
