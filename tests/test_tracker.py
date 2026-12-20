import tempfile
import unittest
from pathlib import Path

from tracker import add_application, connect, list_applications, statistics, update_status


class TrackerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.connection = connect(Path(self.temp_dir.name) / "test.db")

    def tearDown(self) -> None:
        self.connection.close()
        self.temp_dir.cleanup()

    def test_add_search_update_and_stats(self) -> None:
        application_id = add_application(
            self.connection,
            company="Example AI",
            role="Generative AI Engineer",
            location="Hyderabad",
            status="applied",
            applied_date="2026-12-20",
        )
        add_application(
            self.connection,
            company="Example Bank",
            role="Data Analyst",
            status="saved",
            applied_date="2026-12-19",
        )

        self.assertEqual(len(list_applications(self.connection, search="AI")), 1)
        self.assertTrue(update_status(self.connection, application_id, "assessment"))
        stats = statistics(self.connection)
        self.assertEqual(stats["assessment"], 1)
        self.assertEqual(stats["saved"], 1)
        self.assertEqual(stats["total"], 2)


if __name__ == "__main__":
    unittest.main()
