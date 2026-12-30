"""Run offline with python3 -m unittest discover -s .github/scripts."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from xml.etree import ElementTree

import update_langs as cards


class LanguageCardTests(unittest.TestCase):
    @patch.object(cards, 'gh_get_json')
    def test_multiple_pages_only_include_public_owned_sources(self, get):
        repo = {"name": "one", "owner": {"login": cards.USERNAME}}
        first = [repo, dict(repo, private=True), dict(repo, owner={"login": "someone-else"})]
        first.extend([dict(repo, fork=True)] * 97)
        get.side_effect = [
            first, {"Go": 25, "CSS": 500},
            [dict(repo, name="two")], {"Go": 50, "Java": 25},
        ]
        self.assertEqual(cards.fetch_top_langs(), [("Go", 75.0), ("Java", 25.0)])
        self.assertTrue(get.call_args_list[2].args[0].endswith("&page=2"))
        self.assertEqual(get.call_count, 4)

    @patch.object(cards, 'gh_get_json')
    def test_network_failure_and_empty_results_keep_old_files(self, get):
        with tempfile.TemporaryDirectory() as folder, patch.object(cards, 'OUT_DIR', folder):
            path = Path(folder, "langs-dark.svg")
            path.write_text("previous")
            get.side_effect = [TimeoutError(), []]
            for _ in range(2):
                cards.main()
                self.assertEqual(path.read_text(), "previous")
                self.assertFalse(Path(folder, "langs-light.svg").exists())

    def test_language_labels_are_text_in_both_themes(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder, "card.svg")
            for dark in (True, False):
                cards.render_card([("A&B<C>", 100)], path, dark)
                self.assertIn("A&B<C>", list(ElementTree.parse(path).getroot().itertext()))
