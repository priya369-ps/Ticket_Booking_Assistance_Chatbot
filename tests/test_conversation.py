import unittest
from datetime import date, timedelta

from ticket_booking.booking import create_booking
from ticket_booking.catalog import get_fare_options
from ticket_booking.conversation import create_conversation, process_message


class ConversationTests(unittest.TestCase):
    def setUp(self):
        self.conversation = create_conversation()
        self.options = []

    def send(self, message):
        reply = process_message(
            self.conversation,
            message,
            self.options,
            create_booking,
        )
        if self.conversation["step"] == "choose_option":
            self.options = get_fare_options(
                self.conversation["mode"],
                self.conversation["source"],
                self.conversation["destination"],
                self.conversation["travel_date"],
                self.conversation["passengers"],
            )
        return reply

    def reach_mode_step(self):
        self.send("Delhi")
        self.send("Mumbai")
        self.send((date.today() + timedelta(days=1)).isoformat())
        self.send("2")

    def test_invalid_values_do_not_advance_the_flow(self):
        self.assertIn("departure city", self.send(" "))
        self.assertEqual(self.conversation["step"], "source")

        self.send("Delhi")
        self.assertIn("different", self.send("delhi"))
        self.assertEqual(self.conversation["step"], "destination")

        self.send("Mumbai")
        self.assertIn("YYYY-MM-DD", self.send("tomorrow"))
        self.assertEqual(self.conversation["step"], "date")

    def test_confirmation_creates_a_ticket_with_expected_total(self):
        self.reach_mode_step()
        self.send("flight")
        self.send("1")
        response = self.send("yes")

        booking = self.conversation["booking"]
        self.assertEqual(self.conversation["step"], "complete")
        self.assertTrue(booking["booking_id"].startswith("TKT-"))
        self.assertEqual(booking["total_price"], 8400)
        self.assertIn(booking["booking_id"], response)

    def test_cancel_does_not_create_a_ticket(self):
        self.reach_mode_step()
        self.send("bus")
        self.send("2")
        self.send("no")

        self.assertEqual(self.conversation["step"], "cancelled")
        self.assertIsNone(self.conversation["booking"])

    def test_fare_total_scales_by_passenger_count(self):
        options = get_fare_options(
            "train", "Delhi", "Mumbai",
            (date.today() + timedelta(days=1)).isoformat(), 3
        )
        self.assertEqual(options[0]["total_price"], options[0]["price_per_person"] * 3)


if __name__ == "__main__":
    unittest.main()
