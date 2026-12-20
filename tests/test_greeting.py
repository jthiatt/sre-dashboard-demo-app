import unittest

import telemetry
from greeting import MAX_DELAY_MS, delay_ms, greet, route


class GreetTest(unittest.TestCase):
    def test_greets_by_name(self):
        self.assertEqual(greet("Ada"), "Hello, Ada!")

    def test_greets_the_world_without_a_name(self):
        self.assertEqual(greet(), "Hello, world!")
        self.assertEqual(greet("  "), "Hello, world!")


class RouteTest(unittest.TestCase):
    def test_root_reads_the_name(self):
        self.assertEqual(route("/?name=Grace"), (200, "Hello, Grace!"))

    def test_health(self):
        self.assertEqual(route("/healthz"), (200, "ok"))

    def test_unknown_path(self):
        self.assertEqual(route("/nope")[0], 404)


class OrderTest(unittest.TestCase):
    """/order is pretend work for trying SLOs: it fails or slows down on request."""

    def test_order_succeeds_or_fails_on_purpose(self):
        self.assertEqual(route("/order"), (200, "order placed"))
        self.assertEqual(route("/order?fail=1")[0], 500)
        self.assertEqual(route("/order?fail=0&ms=10")[0], 200)

    def test_delay_is_capped_and_only_for_orders(self):
        self.assertEqual(delay_ms("/order?ms=250"), 250)
        self.assertEqual(delay_ms("/order?ms=999999"), MAX_DELAY_MS)
        self.assertEqual(delay_ms("/order?ms=-5"), 0)
        self.assertEqual(delay_ms("/order?ms=soon"), 0)
        self.assertEqual(delay_ms("/?ms=250"), 0)


class TelemetryTest(unittest.TestCase):
    def test_without_an_endpoint_spans_do_nothing(self):
        with telemetry.span("GET", "/order") as r:
            r.status = 500
        self.assertEqual(r.status, 500)


if __name__ == "__main__":
    unittest.main()
