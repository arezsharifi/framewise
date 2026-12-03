import unittest

from framewise import Policy, simulate


class SimulateTests(unittest.TestCase):
    def test_fifo_keeps_insertion_order_after_hit(self) -> None:
        result = simulate([1, 2, 1, 3], capacity=2, policy=Policy.FIFO)

        self.assertEqual(result.events[2].frames, (1, 2))
        self.assertEqual(result.events[3].frames, (2, 3))
        self.assertEqual(result.events[3].evicted, 1)
        self.assertEqual((result.hits, result.misses), (1, 3))

    def test_lru_hit_changes_eviction_order(self) -> None:
        result = simulate([1, 2, 1, 3], capacity=2, policy="LRU")

        self.assertEqual(result.events[2].frames, (2, 1))
        self.assertEqual(result.events[3].frames, (1, 3))
        self.assertEqual(result.events[3].evicted, 2)

    def test_policies_can_have_different_hit_counts(self) -> None:
        references = [1, 2, 1, 3, 1]

        fifo = simulate(references, capacity=2, policy="FIFO")
        lru = simulate(references, capacity=2, policy="LRU")

        self.assertEqual(fifo.hits, 1)
        self.assertEqual(lru.hits, 2)
        self.assertEqual(lru.hit_rate, 0.4)

    def test_empty_input_has_zero_hit_rate(self) -> None:
        result = simulate([], capacity=1, policy="FIFO")

        self.assertEqual(result.events, ())
        self.assertEqual(result.hits, 0)
        self.assertEqual(result.misses, 0)
        self.assertEqual(result.hit_rate, 0.0)

    def test_repeated_page_is_hit_even_with_one_frame(self) -> None:
        result = simulate([7, 7, 7], capacity=1, policy="LRU")

        self.assertEqual((result.hits, result.misses), (2, 1))
        self.assertTrue(all(event.frames == (7,) for event in result.events))

    def test_invalid_capacity_is_rejected(self) -> None:
        for capacity in (0, -1, True):
            with self.subTest(capacity=capacity):
                with self.assertRaisesRegex(ValueError, "positive integer"):
                    simulate([], capacity=capacity, policy="FIFO")

    def test_invalid_policy_is_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "FIFO.*LRU"):
            simulate([], capacity=1, policy="random")

    def test_event_steps_start_at_one(self) -> None:
        result = simulate([4, 5], capacity=2, policy="FIFO")
        self.assertEqual([event.step for event in result.events], [1, 2])


if __name__ == "__main__":
    unittest.main()