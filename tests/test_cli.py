import contextlib
import io
import unittest

from framewise.cli import main


class CommandLineTests(unittest.TestCase):
    def test_main_prints_events_and_summary(self) -> None:
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            status = main(["--capacity", "2", "--policy", "LRU", "1", "2", "1", "3"])

        self.assertEqual(status, 0)
        text = output.getvalue()
        self.assertIn("Step  Page  Result", text)
        self.assertIn("1 hits, 3 misses", text)
        self.assertIn("[1, 3]", text)

    def test_nonpositive_capacity_is_a_parser_error(self) -> None:
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as raised:
                main(["--capacity", "0", "--policy", "FIFO", "1"])
        self.assertEqual(raised.exception.code, 2)


if __name__ == "__main__":
    unittest.main()