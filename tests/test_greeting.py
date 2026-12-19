import unittest

from greeting import greet, route


class GreetTest(unittest.TestCase):
    def test_greets_by_name(self):
        self.assertEqual(greet("Ada"), "Hi, Ada!")  # wrong on purpose: this branch shows a failing build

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


if __name__ == "__main__":
    unittest.main()
