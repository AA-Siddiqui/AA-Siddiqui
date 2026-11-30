from datetime import datetime, timezone
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

from scripts import update_charts as charts


NOW = datetime(2026, 11, 30, 2, 17, tzinfo=timezone.utc)
CALENDAR = {
    "totalContributions": 3,
    "weeks": [{"contributionDays": [
        {"date": "2026-11-29", "contributionCount": 0, "contributionLevel": "NONE"},
        {"date": "2026-11-30", "contributionCount": 3, "contributionLevel": "FOURTH_QUARTILE"},
    ]}],
}


def repo(language):
    return {"primaryLanguage": {"name": language, "color": "#ffa116"} if language else None}


def page(nodes, has_next=False, cursor=None):
    return {"repositories": {"nodes": nodes, "pageInfo": {"hasNextPage": has_next, "endCursor": cursor}}}


class ChartTests(unittest.TestCase):
    def test_paginates_repositories_and_uses_public_scope(self):
        responses = [
            {"contributionsCollection": {"contributionCalendar": CALENDAR}},
            page([repo("Python"), repo(None)], True, "page-2"),
            page([repo("Rust")]),
        ]
        with patch.object(charts, "graphql", side_effect=responses) as api:
            _, repos = charts.collect_stats("owner", "token", False, NOW)
        self.assertEqual(len(repos), 3)
        self.assertEqual(api.call_args_list[1].args[1]["privacy"], "PUBLIC")
        self.assertEqual(api.call_args_list[2].args[1]["after"], "page-2")

    def test_private_mode_does_not_filter_out_private_repositories(self):
        with patch.object(charts, "graphql", side_effect=[
            {"contributionsCollection": {"contributionCalendar": CALENDAR}}, page([]),
        ]) as api:
            charts.collect_stats("owner", "token", True, NOW)
        self.assertIsNone(api.call_args_list[1].args[1]["privacy"])

    def test_failed_fetch_leaves_existing_charts_intact(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ["contributions.svg", "languages.svg"]:
                (root / name).write_text("original", encoding="utf-8")
            with patch.object(charts, "collect_stats", side_effect=RuntimeError("API unavailable")):
                with self.assertRaises(RuntimeError):
                    charts.update_charts("owner", "token", False, root, NOW)
            self.assertTrue(all(path.read_text() == "original" for path in root.iterdir()))

    def test_language_counts_escape_labels_and_handle_no_language(self):
        svg = charts.render_languages([repo("C++"), repo("C++"), repo("A&B<lang>"), repo(None)], "2026-11-30", False)
        root = ET.fromstring(svg)
        self.assertIn("4 public owned", root.attrib["aria-label"])
        self.assertIn("C++ 2", root.attrib["aria-label"])
        self.assertIn("A&amp;B&lt;lang&gt;", svg)
        self.assertIn("No repositories", charts.render_languages([], "2026-11-30", False))

    def test_contribution_cells_keep_dates_counts_and_weekday_positions(self):
        svg = charts.render_contributions(CALENDAR, "2026-11-30")
        root = ET.fromstring(svg)
        ns = {"svg": "http://www.w3.org/2000/svg"}
        cells = [node for node in root.findall("svg:rect", ns) if node.find("svg:title", ns) is not None]
        self.assertEqual([node.attrib["y"] for node in cells], ["132", "150"])
        self.assertEqual(cells[1].find("svg:title", ns).text, "2026-11-30: 3 contributions")
        self.assertEqual(cells[1].attrib["fill"], "#ffa116")

    def test_does_not_loop_on_repeated_pagination_cursor(self):
        with patch.object(charts, "graphql", side_effect=[
            {"contributionsCollection": {"contributionCalendar": CALENDAR}},
            page([], True, "same"), page([], True, "same"),
        ]):
            with self.assertRaisesRegex(RuntimeError, "pagination"):
                charts.collect_stats("owner", "token", False, NOW)

    def test_leap_year_window_stays_within_one_year(self):
        now = datetime(2028, 2, 29, 2, 17, tzinfo=timezone.utc)
        with patch.object(charts, "graphql", side_effect=[
            {"contributionsCollection": {"contributionCalendar": CALENDAR}}, page([]),
        ]) as api:
            charts.collect_stats("owner", "token", False, now)
        start = datetime.fromisoformat(api.call_args_list[0].args[1]["from"])
        self.assertLess((now - start).days, 366)


if __name__ == "__main__":
    unittest.main()
