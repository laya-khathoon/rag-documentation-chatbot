"""The request limit that keeps the free Gemini quota for real visitors."""
import unittest

from app.limits import SlidingWindow


class FakeClock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now

    def advance(self, seconds):
        self.now += seconds


def make_window(limit=3, window=60, max_keys=2000):
    clock = FakeClock()
    return SlidingWindow(limit=limit, window_seconds=window, clock=clock,
                         max_keys=max_keys), clock


class AllowTests(unittest.TestCase):
    def test_calls_up_to_the_limit_are_allowed(self):
        window, _ = make_window()
        self.assertEqual([window.allow("a") for _ in range(3)], [True] * 3)

    def test_one_call_over_the_limit_is_refused(self):
        window, _ = make_window()
        for _ in range(3):
            window.allow("a")
        self.assertFalse(window.allow("a"))

    def test_keys_do_not_share_a_counter(self):
        window, _ = make_window()
        for _ in range(3):
            window.allow("a")
        self.assertTrue(window.allow("b"))

    def test_the_window_slides(self):
        window, clock = make_window()
        for _ in range(3):
            window.allow("a")
        self.assertFalse(window.allow("a"))
        clock.advance(60)
        self.assertTrue(window.allow("a"))

    def test_a_refused_call_does_not_extend_the_lock(self):
        window, clock = make_window()
        for _ in range(3):
            window.allow("a")
        clock.advance(30)
        self.assertFalse(window.allow("a"))
        clock.advance(30)
        self.assertTrue(window.allow("a"))


class RetryAfterTests(unittest.TestCase):
    def test_zero_when_the_caller_may_call_now(self):
        window, _ = make_window()
        window.allow("a")
        self.assertEqual(window.retry_after("a"), 0)

    def test_counts_down_to_the_end_of_the_window(self):
        window, clock = make_window()
        for _ in range(3):
            window.allow("a")
        self.assertEqual(window.retry_after("a"), 60)
        clock.advance(20)
        self.assertEqual(window.retry_after("a"), 40)

    def test_never_returns_zero_while_locked(self):
        window, clock = make_window()
        for _ in range(3):
            window.allow("a")
        clock.advance(59.6)
        self.assertGreaterEqual(window.retry_after("a"), 1)


class StoreTests(unittest.TestCase):
    def test_the_key_store_is_bounded(self):
        window, _ = make_window(limit=1, max_keys=2)
        window.allow("a")
        window.allow("b")
        window.allow("c")
        self.assertEqual(len(window._hits), 2)
        self.assertNotIn("a", window._hits)

    def test_forget_clears_one_key(self):
        window, _ = make_window(limit=1)
        window.allow("a")
        window.forget("a")
        self.assertTrue(window.allow("a"))


if __name__ == "__main__":
    unittest.main()
