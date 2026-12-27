"""Short offline checks only. No capture, GUI, fabricated traces or background work."""
from contextlib import redirect_stdout
from dataclasses import fields
import csv
import io
import os
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from perception.privacy import Disclosure, Frame
from scripts import check_capture_writes as checker


class LocalPreviewContract(unittest.TestCase):
    @unittest.skipUnless(sys.platform == 'win32', 'Windows capture transport')
    def test_bounded_mapping_and_status(self):
        from runtime.ipc import MAP_BYTES, MAX_PIXELS, SLOTS, STRIDE, WIRE

        self.assertEqual(SLOTS, 3)
        self.assertEqual(MAX_PIXELS, 4096 * 2304)
        self.assertEqual(STRIDE, 64 + MAX_PIXELS * 4)
        self.assertEqual(MAP_BYTES, 113246464)
        self.assertEqual(WIRE.size, 1096)

    def test_export_and_representation(self):
        self.assertIs(Disclosure.export_allowed(), False)
        pixels = next(f for f in fields(Frame) if f.name == "pixels")
        self.assertFalse(pixels.repr)
        self.assertFalse(pixels.compare)


class OperationPolicy(unittest.TestCase):
    def test_transient_and_extensionless_writes_require_review(self):
        for op in ("WriteFile", "CreateFileMapping", "SetDispositionInformationEx",
                   "SetRenameInformationFile", "SetEndOfFileInformationFile",
                   "SetLinkInformationFile", "SetAllocationInformationFile",
                   "FileSystemControl", "FlushBuffersFile", "DeviceIoControl"):
            with self.subTest(operation=op):
                self.assertIsNotNone(checker.classify(op, ""))

    def test_read_only_exception_is_narrow(self):
        read = "Desired Access: Generic Read, Disposition: Open, OpenResult: Opened"
        self.assertIsNone(checker.classify("CreateFile", read))
        for flags in ("", read.replace("Read", "Write"), read.replace("Open,", "OpenIf,"),
                      read + ", Options: Delete On Close", read.replace("Opened", "Created"),
                      read.replace("Read", "Read, Delete"), read.replace("Read", "Read, Write Data")):
            with self.subTest(flags=flags):
                self.assertEqual(checker.classify("CreateFile", flags), "open/create")

    def test_unknowns_are_reviewed(self):
        self.assertEqual(checker.classify("", ""), "unclassified")
        self.assertIsNone(checker.classify("ReadFile", ""))

    def test_exit_cleanup_does_not_exempt_writes_or_pid_reuse(self):
        self.assertIn("IRP_MJ_CLOSE", checker.EXIT_CLEANUP)
        self.assertTrue(checker.LIFECYCLE.isdisjoint(checker.EXIT_CLEANUP))
        for op in ("WriteFile", "CreateFile", "CreateFileMapping", "SetDispositionInformationFile"):
            with self.subTest(operation=op):
                self.assertNotIn(op, checker.EXIT_CLEANUP)

    def test_late_profiling_exception_is_pathless_and_successful_only(self):
        allowed = checker.expected_exit_record
        self.assertTrue(allowed("Process Profiling", "", "SUCCESS"))
        self.assertFalse(allowed("Process Profiling", __file__, "SUCCESS"))
        self.assertFalse(allowed("Process Profiling", "", ""))
        for operation in (*checker.LIFECYCLE, "WriteFile", "CreateFile", "SetRenameInformationFile"):
            with self.subTest(operation=operation):
                self.assertFalse(allowed(operation, "", "SUCCESS"))


class InputBoundary(unittest.TestCase):
    header = "Time of Day,Process Name,PID,Operation,Path,Result,Detail\n"

    def parse(self, text):
        # Real runner identifiers exercise validation only. No process events are generated.
        return checker.review(io.StringIO(text), [os.getpid()], [os.getppid()])

    def test_duplicate_or_missing_pid_rejected(self):
        current = [os.getpid()]
        for pair in ((current, current), ([], current), (current, [])):
            with self.assertRaises(ValueError):
                checker.review(io.StringIO(self.header), *pair)

    def test_incomplete_or_ambiguous_header_rejected(self):
        for text in ("", self.header.replace("Detail", "Details"),
                     self.header.replace("Time of Day,", ""), self.header.replace("PID", "PID,PID")):
            with self.assertRaises(ValueError):
                self.parse(text)

    def test_truncation_does_not_echo_input(self):
        with self.assertRaisesRegex(ValueError, "^Malformed CSV record 2$"):
            self.parse(self.header + "private data\n")
        with self.assertRaises(csv.Error):
            self.parse(self.header + '"unterminated')

    def test_no_events_is_incomplete(self):
        with redirect_stdout(io.StringIO()) as out:
            self.assertEqual(self.parse(self.header).summary(), 2)
        self.assertIn("INCOMPLETE", out.getvalue())


if __name__ == "__main__":
    unittest.main(verbosity=2)
