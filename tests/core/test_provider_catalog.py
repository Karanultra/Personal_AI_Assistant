"""Offline P01-T04 checks against the production catalog."""
import io
import unittest
from contextlib import redirect_stdout

from providers.base import CAPABILITIES, GATES
from providers.catalog import ModelCatalog, main


def report(*args: str) -> str:
    output = io.StringIO()
    with redirect_stdout(output):
        main(list(args))
    return output.getvalue()


class ProviderCatalogTests(unittest.TestCase):
    def test_native_track_documents_transport_only(self):
        review = report("--route", "gemini-rtc")
        self.assertIn("gemini-rtc (gemini-live-1) - unqualified", review)
        self.assertIn("/v1beta/interactions/{id}:webrtc", review)
        self.assertIn("WebRTC native RTP video track", review)
        self.assertIn("interaction.connected", review)
        self.assertIn("C2 Ongoing model input: Documented", review)
        self.assertIn("C3 Model awareness during reasoning and action: Unknown", review)
        self.assertIn("Capabilities awaiting proof: C1, C2, C3, C4, C5, C6", review)
        self.assertIn("Pending gates: G01, G02, G03, G04, G05, G06, G07", review)
        self.assertIn("https://aistudio.google.com/docs/live-api/live-interactions", review)
        self.assertIn("https://aistudio.google.com/docs/models/gemini-live-1", review)
        self.assertNotIn("gemini-rtc-jpeg", review)

    def test_access_and_live_evidence_remain_separate(self):
        result = ModelCatalog.qualify("gemini-rtc")
        self.assertFalse(result.eligible)
        self.assertIn("Account or local runtime unverified", result.blockers)
        self.assertIn("Provider region unverified", result.blockers)
        self.assertIn("No reviewed live integration", result.blockers)
        self.assertTrue(GATES.issubset(result.blockers))
        self.assertTrue(set(CAPABILITIES).issubset(result.blockers))
        self.assertNotIn("No eligible ongoing video transport", result.blockers)

    def test_both_jpeg_transports_are_excluded(self):
        for route, transport in (("gemini-rtc-jpeg", "WebRTC"), ("gemini-jpeg", "WebSocket")):
            with self.subTest(route=route):
                result = ModelCatalog.qualify(route)
                self.assertFalse(result.eligible)
                self.assertIn("No eligible ongoing video transport", result.blockers)
                review = report("--route", route)
                self.assertIn(f"Transport: {transport}", review)
                self.assertIn("input.video.append", review)
                self.assertIn("C2 Ongoing model input: Unsupported", review)

    def test_local_preview_has_no_cloud_region_or_live_eligibility(self):
        result = ModelCatalog.qualify("windows-preview")
        self.assertFalse(result.eligible)
        self.assertNotIn("Provider region unverified", result.blockers)
        self.assertIn("Provider region: Not applicable", report("--route", "windows-preview"))

    def test_unknown_route_cannot_fall_back_to_another_transport(self):
        result = ModelCatalog.qualify("gemini")
        self.assertFalse(result.eligible)
        self.assertIn("Unknown provider route", result.blockers)

    def test_default_report_covers_each_preview_summary_route_once(self):
        routes = [line.split(" · ")[0] for line in ModelCatalog.summary().splitlines()]
        reviews = report().strip().split("\n\n")
        self.assertEqual([review.split()[0] for review in reviews], routes)
        self.assertEqual(len(routes), len(set(routes)))
        for review in reviews:
            for capability in CAPABILITIES:
                self.assertIn(f"  {capability}:", review)
