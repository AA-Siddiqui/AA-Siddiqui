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



class ChartTests(unittest.TestCase):
    def test_fetches_only_the_contribution_calendar(self):
        with patch.object(charts, "graphql", return_value={
            "contributionsCollection": {"contributionCalendar": CALENDAR},
        }) as api:
            result = charts.collect_stats("owner", "token", NOW)
        self.assertEqual(result, CALENDAR)
        api.assert_called_once()
        self.assertNotIn("repositories", api.call_args.args[0])

    def test_writes_only_the_contribution_chart(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with patch.object(charts, "collect_stats", return_value=CALENDAR):
                charts.update_charts("owner", "token", root, NOW)
            self.assertEqual([path.name for path in root.iterdir()], ["contributions.svg"])
            ET.parse(root / "contributions.svg")

    def test_failed_fetch_leaves_existing_charts_intact(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ["contributions.svg"]:
                (root / name).write_text("original", encoding="utf-8")
            with patch.object(charts, "collect_stats", side_effect=RuntimeError("API unavailable")):
                with self.assertRaises(RuntimeError):
                    charts.update_charts("owner", "token", root, NOW)
            self.assertTrue(all(path.read_text() == "original" for path in root.iterdir()))

    def test_contribution_cells_keep_dates_counts_and_weekday_positions(self):
        svg = charts.render_contributions(CALENDAR, "2026-11-30")
        root = ET.fromstring(svg)
        ns = {"svg": "http://www.w3.org/2000/svg"}
        cells = [node for node in root.findall("svg:rect", ns) if node.find("svg:title", ns) is not None]
        self.assertEqual([node.attrib["y"] for node in cells], ["132", "150"])
        self.assertEqual(cells[1].find("svg:title", ns).text, "2026-11-30: 3 contributions")
        self.assertEqual(cells[1].attrib["fill"], "#ffa116")

    def test_leap_year_window_stays_within_one_year(self):
        now = datetime(2028, 2, 29, 2, 17, tzinfo=timezone.utc)
        with patch.object(charts, "graphql", return_value={
            "contributionsCollection": {"contributionCalendar": CALENDAR},
        }) as api:
            charts.collect_stats("owner", "token", now)
        start = datetime.fromisoformat(api.call_args_list[0].args[1]["from"])
        self.assertLess((now - start).days, 366)


if __name__ == "__main__":
    unittest.main()
