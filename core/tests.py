from django.test import SimpleTestCase, TestCase
from django.urls import reverse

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


class HomePageTests(TestCase):
    def setUp(self):
        self.response = self.client.get("/")

    def test_home_returns_200(self):
        self.assertEqual(self.response.status_code, 200)

    def test_home_shows_intro_paragraph(self):
        self.assertContains(self.response, "Bu site benim kayıt defterim")

    def test_about_link_text_matches_menu(self):
        self.assertContains(self.response, "Hakkında →")
        self.assertNotContains(self.response, "Hakkımda →")

    def test_about_link_points_to_about_page(self):
        self.assertContains(
            self.response,
            f'href="{reverse("about")}" class="identity-link">Hakkında →</a>',
        )
