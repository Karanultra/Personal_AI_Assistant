"""Exercise real Qt Core timers without a desktop, capture source or GUI widgets."""
import unittest

from PySide6.QtCore import QCoreApplication, QEventLoop, QObject, QTimer

from desktop_ui.watchdog import UiWatchdog


class WatchdogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QCoreApplication.instance() or QCoreApplication([])

    def setUp(self):
        self.owner = QObject()
        self.loop = QEventLoop()
        self.expirations = 0
        self.watchdog = UiWatchdog(self.owner, self.expire)
        self.addCleanup(self.watchdog.clear)

    def expire(self):
        self.expirations += 1
        self.loop.quit()

    def process_events(self, limit_ms: int):
        cutoff = QTimer(self.owner)
        cutoff.setSingleShot(True)
        cutoff.timeout.connect(self.loop.quit)
        cutoff.start(limit_ms)
        self.loop.exec()
        cutoff.stop()

    def test_stop_does_not_extend_a_nearly_expired_picker(self):
        self.watchdog.arm_user_selection(25)
        self.watchdog.arm(3000, keep_earlier=True)
        self.assertEqual(self.watchdog.timer.interval(), 25)
        self.process_events(1000)
        self.assertEqual(self.expirations, 1)
        self.assertFalse(self.watchdog.timer.isActive())
        self.assertFalse(self.watchdog.expire_if_due())

    def test_stop_shortens_a_long_picker_deadline(self):
        self.watchdog.arm_user_selection()
        self.assertEqual(self.watchdog.timer.interval(), 120_000)
        self.watchdog.arm(30, keep_earlier=True)
        self.process_events(1000)
        self.assertEqual(self.expirations, 1)

    def test_leaving_the_picker_restores_the_automated_limit(self):
        self.watchdog.arm_user_selection(300_000)
        with self.assertRaises(ValueError):
            self.watchdog.arm(15_001)
        self.watchdog.arm(2500)
        self.assertEqual(self.watchdog.timer.interval(), 2500)
        self.assertFalse(self.watchdog.expire_if_due())

    def test_clearing_prevents_expiry_and_allows_a_fresh_arm(self):
        self.watchdog.arm(10)
        self.watchdog.clear()
        self.process_events(35)
        self.assertFalse(self.watchdog.expire_if_due())
        self.assertEqual(self.expirations, 0)
        self.watchdog.arm(15)
        self.process_events(1000)
        self.assertEqual(self.expirations, 1)

    def test_replacing_deadline_disarms_old_timer(self):
        self.watchdog.arm(10)
        self.watchdog.arm(15_000)
        self.process_events(35)
        self.assertEqual(self.expirations, 0)
        self.assertTrue(self.watchdog.timer.isActive())
        self.assertFalse(self.watchdog.expire_if_due())

    def test_bounds_apply_to_normal_and_stop_deadlines(self):
        for ms in (0, -1, 15_001):
            for keep in (False, True):
                with self.subTest(ms=ms, keep_earlier=keep):
                    with self.assertRaises(ValueError):
                        self.watchdog.arm(ms, keep_earlier=keep)
