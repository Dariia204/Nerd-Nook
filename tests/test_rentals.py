import sqlite3
import tempfile
from pathlib import Path
import unittest
from src.db import init_db
from src.rentals import RentalError, next_state, request_rental


class TestNerdNookRentals(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmp.name) / "test.db"
        self.conn = sqlite3.connect(str(self.db_path))
        self.conn.row_factory = sqlite3.Row
        init_db(self.conn)

    def tearDown(self) -> None:
        self.conn.close()
        self.tmp.cleanup()

    def test_state_machine_allowed_and_rejected(self) -> None:
        self.assertEqual(next_state("Reserved", "confirmPickup", copy_intact=True), "Active")
        self.assertEqual(next_state("Active", "after(rentalDays)"), "Overdue")
        self.assertEqual(next_state("Overdue", "returnCopy"), "Returned")
        self.assertEqual(next_state("Cancelled", "cancel"), "Cancelled")

        with self.assertRaises(RentalError):
            next_state("Cancelled", "confirmPickup")

    def test_request_rental_success_and_max_two_active_limit(self) -> None:
        r1 = request_rental(self.conn, reader_id=1, comic_issue_id=1)
        self.assertEqual(r1["status"], "Reserved")

        r2 = request_rental(self.conn, reader_id=1, comic_issue_id=1)
        self.assertEqual(r2["status"], "Reserved")

        with self.assertRaises(RentalError) as ctx:
            request_rental(self.conn, reader_id=1, comic_issue_id=1)
        self.assertEqual(ctx.exception.status_code, 409)

    def test_out_of_stock_rejected(self) -> None:
        with self.assertRaises(RentalError) as ctx:
            request_rental(self.conn, reader_id=2, comic_issue_id=2)
        self.assertEqual(ctx.exception.status_code, 409)


if __name__ == "__main__":
    unittest.main()