"""Timing policy only. Real source selection and paints require Windows acceptance."""
import sys
import time
import unittest

if sys.platform == "win32":
    from perception.frames import FrameTiming


@unittest.skipUnless(sys.platform == "win32", "Windows frame reader and QPC")
class FrameTimingTests(unittest.TestCase):
    def setUp(self):
        self.limit = 250_000_000
        self.timing = FrameTiming(self.limit)
        self.now = time.perf_counter_ns()

    def test_static_source_gets_one_due_rescan_without_another_notification(self):
        due = self.now + 1_000_000
        self.assertTrue(self.timing.begin_scan(True, self.now))
        self.assertFalse(self.timing.due(due, self.now))
        self.assertFalse(self.timing.begin_scan(False, due - 1))
        self.assertTrue(self.timing.begin_scan(False, due))
        self.assertTrue(self.timing.due(due, due))
        self.assertFalse(self.timing.begin_scan(False, due + 1))

    def test_early_slot_does_not_block_an_older_ready_slot(self):
        for delta in (400, 200, 300):
            self.assertFalse(self.timing.due(self.now + delta, self.now))
        self.assertTrue(self.timing.due(self.now - 100, self.now))
        self.assertEqual(self.timing.max_lead_ns, 400)
        self.assertFalse(self.timing.begin_scan(False, self.now + 199))
        self.assertTrue(self.timing.begin_scan(False, self.now + 200))

    def test_new_notification_replaces_the_previous_scan_deadline(self):
        self.assertFalse(self.timing.due(self.now + self.limit, self.now))
        self.assertTrue(self.timing.begin_scan(True, self.now + 1))
        self.assertFalse(self.timing.begin_scan(False, self.now + self.limit))

    def test_busy_slot_retries_once_without_another_frame_event(self):
        self.assertTrue(self.timing.begin_scan(True, self.now))
        self.timing.retry_busy_slot()
        self.assertTrue(self.timing.begin_scan(False, self.now + 1))
        self.assertFalse(self.timing.begin_scan(False, self.now + 2))

    def test_busy_slot_takes_priority_over_future_timestamp_in_either_order(self):
        for busy_first in (True, False):
            with self.subTest(busy_first=busy_first):
                if busy_first:
                    self.timing.retry_busy_slot()
                self.assertFalse(self.timing.due(self.now + 100, self.now))
                if not busy_first:
                    self.timing.retry_busy_slot()
                self.assertTrue(self.timing.begin_scan(False, self.now + 1))

    def test_age_limit_applies_at_completion_of_copy(self):
        self.assertFalse(self.timing.expired(self.now, self.now + self.limit))
        self.assertTrue(self.timing.expired(self.now, self.now + self.limit + 1))

    def test_large_forward_jump_is_rejected_without_scheduling_a_retry(self):
        with self.assertRaisesRegex(ValueError, "ahead of local QPC"):
            self.timing.due(self.now + self.limit + 1, self.now)
        self.assertIsNone(self.timing.retry_ns)
