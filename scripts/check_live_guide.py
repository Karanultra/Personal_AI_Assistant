"""Operator-run #46. Local panel check by default. Never reads a configured key."""

from __future__ import annotations

import argparse
import asyncio
from collections import deque
import ctypes
from ctypes import wintypes
import logging
import os
from pathlib import Path
import secrets
import sys
from tempfile import TemporaryDirectory
from threading import Event, Thread
from time import monotonic, perf_counter_ns

ROOT = Path(__file__).resolve().parents[1]
if __name__ == "__main__":
    sys.path.insert(0, str(ROOT))

import comtypes
import psutil
import win32gui
import win32process
from PySide6.QtCore import QRect, Qt, QTimer
from PySide6.QtGui import QColor, QFont, QImage, QPainter
from PySide6.QtWidgets import (
    QApplication, QCheckBox, QDialog, QDialogButtonBox, QLabel, QLineEdit, QVBoxLayout, QWidget,
)

from providers.gemini_live import GeminiTrial, key_hint
from providers.live_transport import (
    Blocked, Grant, LIMIT, LiveTransport, MAX_EXTRA_PER_TURN, MAX_EXTRA_REPORTS, MAX_REPLACEMENTS,
    MAX_TIMED_STARTS, PANEL, RECIPIENT, REPORT_REVEAL_NS, SIZE, Sample, TrialStopped, report,
)
from runtime.session import SessionController
from runtime.settings import Settings
from runtime.windows import OwnerKey
from storage.secrets import SecretVault

WORDS = ("apple arrow badge beach bell bird boat book bowl bread brick brush cable cake candy "
         "chair cheese chess clock cloud coast crown cup dance desk eagle earth field flower "
         "forest garden glass grape green horse house island kite lamp leaf lemon light lion "
         "maple milk moon music ocean orange paper pearl piano pink plane plant purple rabbit "
         "rain river road rock rose ship sky snow spoon star stone storm sun tiger tower train "
         "tree truck water white window yellow zebra").split()
TITLE = "Public word panel - Windows Agent"
ACTION = QRect(48, 514, 614, 72)
STOP = QRect(686, 514, 268, 72)


def trial_limits(timed):
    if timed:
        return f"Up to {MAX_TIMED_STARTS} starts, {LIMIT} changes or 5 minutes."
    return f"Up to {LIMIT} tasks or 5 minutes."


def foreground(owner):
    return (win32gui.GetForegroundWindow() == owner.hwnd and win32gui.IsWindow(owner.hwnd)
            and win32process.GetWindowThreadProcessId(owner.hwnd)[1] == owner.pid == os.getpid()
            and win32gui.IsWindowVisible(owner.hwnd) and not win32gui.IsIconic(owner.hwnd))


def matcher(owner):
    dll = ctypes.CDLL(str(Settings().helper.with_name("public_panel.dll")))
    compare = dll.match_panel
    compare.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_char_p,
                        ctypes.c_size_t, ctypes.c_char_p, ctypes.c_size_t]
    compare.restype = ctypes.c_int

    def match(frame, expected):
        result = compare(owner.hwnd, frame.width, frame.height, frame.pixels, len(frame.pixels),
                         expected, len(expected))
        if result < 0:
            raise Blocked("Window ownership or geometry changed")
        return result == 1

    return match


def network(trial, vault, handle):
    comtypes.CoInitialize()
    try:
        asyncio.run(trial.run(vault, handle))
    except Exception as exc:
        trial.fail(exc)
    finally:
        trial.live.stop()
        comtypes.CoUninitialize()


def label(painter, rect, text, px, color="#f0f6ff", bold=False):
    font = QFont("Segoe UI")
    font.setPixelSize(px)
    font.setBold(bold)
    painter.setFont(font)
    painter.setPen(QColor(color))
    painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, text)


class Panel(QWidget):
    def __init__(self, vault=None, handle=None, *, assisted=False, timed=False, structured=False):
        super().__init__()
        self.assisted = assisted
        self.timed = timed
        self.structured = structured
        self.last_stage = ""
        self.setWindowTitle(TITLE)
        self.setWindowFlags(Qt.WindowType.Window | Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_OpaquePaintEvent)
        self.resize(round(1000 / self.devicePixelRatioF()), round(640 / self.devicePixelRatioF()))
        self.owner = OwnerKey(int(self.winId()), os.getpid(), round(psutil.Process().create_time()*1000))
        self.match = matcher(self.owner)
        self.vault, self.handle = vault, handle
        self.capture = SessionController(Settings())
        self.drawings = deque(maxlen=10)
        self.word = "" if timed else "ready"
        self.marker = secrets.randbits(48)
        self.sequence = self.revision = self.last = self.matches = 0
        self.generation = None
        self.mirror = self.pending_paint = self.trial = self.worker = None
        self.mode = "start"
        self.reason = ""
        self.deadline = monotonic() + 120
        self.progress = monotonic()
        self.last_source = self.progress
        self.ready_at = None
        self.exit_code = 1
        self.picker_started = False
        self.timer = QTimer(self)
        self.timer.setTimerType(Qt.TimerType.PreciseTimer)
        self.timer.timeout.connect(self.tick)
        self.timer.start(25)

    def render_panel(self):
        # The only permitted image. No screen copy, text field, title or model
        # output is ever drawn into it. A fresh public pattern binds this run.
        self.sequence += 1
        image = QImage(*PANEL, QImage.Format.Format_RGB32)
        image.fill(QColor("#f7faf9"))
        with QPainter(image) as p:
            if self.structured and self.word:
                # Make the change from the neutral panel visible across both
                # rows. Leave the session marker and motion bar untouched.
                p.fillRect(0, 24, 640, 308, QColor("#12283c"))
                for row, word in enumerate(self.word.split()):
                    label(p, QRect(0, 24 + row * 154, 640, 154), word.upper(), 100, "#ffffff", True)
            elif not self.structured:
                label(p, QRect(0, 0, 640, 350), self.word.replace(" ", "\n").upper(),
                      84, "#102e38", True)
            for i in range(48):
                if self.marker & (1 << i):
                    p.fillRect(32 + i * 12, 12, 8, 8, QColor("#acd5d4"))
            p.fillRect((self.sequence * 6) % 570, 338, 68, 10, QColor("#087668"))
        return image

    def instructions(self):
        if self.mode == "start":
            return "Choose public window", "In the picker, choose\nPublic word panel.\nUse window mode."
        if self.mode == "picker":
            return "", "Choose this window.\nThen click here to\nrestore focus."
        if self.mode == "full":
            return "", "Checking pixels.\nKeep the pointer off\nthe white panel."
        if self.mode == "ready":
            if self.handle:
                return "Share panel with Google Gemini Live 1", (
                    "Automatic changes.\nPublic panel only.\nMicrophone off." if self.assisted else
                    "Ready for consent.\nPublic panel only.\nMicrophone off.")
            return "Finish offline check", "Preview verified.\nCloses automatically.\nNo connection."
        if self.mode == "live":
            if self.assisted:
                return "", "Automatic changes.\nKeep this window\nin front."
            if self.trial.live.can_change():
                return "Change words now", "Model busy.\nClick once now."
            return "", "Please wait.\nKeep this window\nin front."
        return "", "Stopping"

    def paintEvent(self, event):
        try:
            self.draw()
        except Exception as exc:
            self.finish(f"Paint failed ({type(exc).__name__})")

    def draw(self):
        with QPainter(self) as p:
            p.scale(1 / self.devicePixelRatioF(), 1 / self.devicePixelRatioF())
            p.fillRect(0, 0, 1920, 1080, QColor("#101b2d"))
            action, hint = self.instructions()
            if self.mode == "closing":
                return
            stamp = perf_counter_ns()
            image = self.render_panel()
            p.drawImage(48, 96, image)
            self.drawings.append((stamp, self.revision, bytes(image.constBits())))
            label(p, QRect(48, 15, 640, 64), "Public word panel", 30, bold=True)
            label(p, QRect(696, 96, 294, 360), hint, 22)
            for box, text, color in ((ACTION, action, "#70e1d0"), (STOP, "Stop (Esc)", "#ffadb1")):
                p.fillRect(box, QColor(color if text else "#223854"))
                label(p, box, text or "Waiting", 22, "#11202c" if text else "#c0cdd9", True)
            label(p, QRect(20, 590, 960, 45), "No microphone or desktop input. Keep the pointer outside the word panel.", 18)
            if self.mirror:
                label(p, QRect(1060, 15, 640, 64), "Local preview of approved pixels", 28)
                p.drawImage(1060, 96, self.mirror)
            if self.mode in ("ready", "live"):
                info = ("Google Gemini Live 1   /   Public panel only   /   Free Tier confirmed by you"
                        if self.handle else "Offline check only. No data leaves this machine.")
                label(p, QRect(48, 670, 1400, 52), info, 24)
                if self.handle:
                    label(p, QRect(48, 726, 1400, 60),
                          f"Google may review free-tier data. {trial_limits(self.timed)} Stop at any time.", 22)
                if self.trial:
                    label(p, QRect(48, 810, 1400, 56), self.trial.stage, 26, "#70e1d0")
            # Keep sustained motion visible outside the video region too.
            p.fillRect(48, 900, (self.sequence * 15) % 1760, 12, QColor("#70e1d0"))
        if self.pending_paint is not None and self.trial:
            self.trial.live.painted(self.pending_paint)
            self.pending_paint = None

    def mousePressEvent(self, event):
        if event.button() != Qt.MouseButton.LeftButton:
            return
        point = (event.position() * self.devicePixelRatioF()).toPoint()
        if STOP.contains(point):
            self.finish("Operator stopped")
        elif ACTION.contains(point):
            try:
                self.press()
            except Exception as exc:
                self.finish(f"Control failed ({type(exc).__name__})")

    def press(self):
        if self.mode == "start":
            self.mode = "picker"
            self.deadline = monotonic() + 125
            self.capture.start()
            self.picker_started = True
        elif self.mode == "ready":
            if monotonic() - self.progress > .25:
                self.finish("No recent public panel")
            elif self.handle is None:
                self.finish("")
            else:
                grant = Grant(self.owner, self.generation, RECIPIENT, True, True, Event())
                live = LiveTransport(grant, foreground=foreground, match=self.match,
                                     timer=self.timed, structured=self.structured)
                live.open()
                self.trial = GeminiTrial(live)
                self.worker = Thread(target=network, args=(self.trial, self.vault, self.handle),
                                     name="operator-live-trial", daemon=True)
                self.mode = "live"
                self.deadline = monotonic() + 305
                self.worker.start()
        elif self.mode == "live" and not self.assisted:
            self.change_words()

    def change_words(self):
        live = self.trial.live
        if live.timer:
            reset = live.reset_panel()
            if reset is not None:
                self.set_panel("", reset)
                return
        if not live.can_change(assisted=self.assisted):
            return
        pair = " ".join(secrets.SystemRandom().sample(WORDS, 2))
        if pair == self.word or any(turn.words == pair for turn in live.turns):
            return
        revision = live.change(pair, assisted=self.assisted)
        if revision != self.revision:
            self.set_panel(pair, revision)

    def set_panel(self, text, revision):
        self.word, self.revision = text, revision
        self.drawings.clear()
        self.mirror = self.pending_paint = None
        self.update()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.finish("Operator stopped")

    def closeEvent(self, event):
        event.ignore()
        self.finish("Window closed")

    def finish(self, reason):
        if self.mode == "closing":
            return
        self.mode, self.reason = "closing", reason
        self.deadline = monotonic() + 5
        if self.trial:
            self.trial.live.stop(reason)
            self.reason = self.trial.failure or reason
        if self.picker_started:
            self.capture.stop()
        self.mirror = self.pending_paint = None
        self.drawings.clear()
        self.update()

    def tick(self):
        if self.mode == "closing":
            done = ((not self.picker_started or self.capture.cleanup_confirmed)
                    and (not self.worker or not self.worker.is_alive()))
            if done or monotonic() > self.deadline:
                self.timer.stop()
                cleanup = "Cleanup deadline exceeded" if not done else self.capture.failure
                if cleanup:
                    self.reason = " | ".join(filter(None, (self.reason, cleanup.strip())))
                self.exit_code = self.summarize()
                QApplication.instance().exit(self.exit_code)
            return
        try:
            self.step()
        except TrialStopped:
            # The worker stopped between the grant check and frame processing.
            # The next tick collects its original result after bounded cleanup.
            return
        except Blocked as exc:
            self.finish(str(exc))
        except Exception as exc:
            self.finish(f"Local trial failed ({type(exc).__name__})")

    def step(self):
        if monotonic() > self.deadline:
            raise Blocked(f"Time limit in {self.mode}")
        if self.mode == "live":
            if self.assisted and self.last_stage != self.trial.stage:
                self.last_stage = self.trial.stage
                print(self.last_stage, flush=True)
            if not self.worker.is_alive():
                self.finish(self.trial.failure or ("" if self.trial.finished else "Session ended early"))
                return
            if self.trial.live.grant.revoked.is_set():
                # The worker has already cut off input and is closing the peer.
                if monotonic() - self.progress > 4:
                    raise Blocked("Media cleanup deadline exceeded")
                return
        self.update()
        if not self.picker_started:
            return
        if self.mode in ("ready", "live"):
            if not foreground(self.owner):
                raise Blocked("Public panel lost focus")
            if monotonic() - self.last_source > 1:
                raise Blocked("No new capture frame for one second")
            if monotonic() - self.progress > 1:
                raise Blocked("No exact panel match for one second. Keep the pointer below the panel")
            if (self.mode == "ready" and not self.handle and monotonic() - self.ready_at >= 2
                    and monotonic() - self.progress <= .25):
                self.finish("")
                return
        update = self.capture.take()
        if update is None:
            return
        if update.terminal or update.error:
            raise Blocked(update.terminal or "Capture ended")
        if self.generation is not None and update.generation != self.generation:
            raise Blocked("Capture layout changed")
        frame = update.frame
        if not frame or frame.number <= self.last:
            return
        self.last_source = monotonic()
        self.last = frame.number
        if self.mode == "picker" and self.deadline - monotonic() > 12:
            self.deadline = monotonic() + 12
        if not foreground(self.owner):
            return
        size = frame.width, frame.height
        if size != tuple(round(v * self.devicePixelRatioF()) for v in (self.width(), self.height())):
            if self.mode in ("ready", "live"):
                raise Blocked("Source dimensions changed")
            return
        if self.mode == "live":
            sample = self.trial.live.publish_media(frame, self.drawings)
        else:
            if not 0 <= perf_counter_ns() - frame.source_ns <= 250_000_000:
                return
            sample = next((Sample(frame.number, frame.source_ns, revision, pixels)
                           for paint, revision, pixels in reversed(self.drawings)
                           if paint <= frame.source_ns and self.match(frame, pixels)), None)
        if not sample:
            return
        self.progress = monotonic()
        if self.mode == "picker":
            # Bind selection twice, before and after a real change to 1080p.
            # A monitor or unrelated source must not pass via dimensions alone.
            if size == SIZE:
                raise Blocked("Select only the named test window")
            self.mode = "full"
            self.small_generation = frame.generation
            self.deadline = monotonic() + 12
            self.drawings.clear()
            self.showFullScreen()
            return
        if size != SIZE:
            raise Blocked("Use the approved 1920 x 1080 display")
        if self.mode == "full":
            if frame.generation == self.small_generation:
                return
            self.matches += 1
            if self.matches >= 8:
                self.generation = frame.generation
                self.mode = "ready"
                self.ready_at = monotonic()
                self.deadline = monotonic() + 120
                print("Local panel verified.", "Review the preview before sharing." if self.handle
                      else "Keep this window in front for two seconds.", flush=True)
        self.mirror = QImage(sample.pixels, *PANEL, PANEL[0] * 4, QImage.Format.Format_RGB32).copy()
        self.pending_paint = sample
        if self.mode == "live" and self.assisted:
            self.change_words()

    def summarize(self):
        if self.trial:
            live = self.trial.live
            print("Panel changes:", "assisted" if self.assisted else "manual")
            if self.assisted and live.structured:
                print("Continuous video, proactive video requested on.")
                print(f"Assisted reveal no earlier than {REPORT_REVEAL_NS / 1e6:.0f} ms into the timer.")
            if self.trial.answer_stage:
                print(self.trial.answer_stage)
            print(f"Event channels opened: {self.trial.channels_opened}. "
                  f"Events received: {self.trial.event_count}. Attachment reported: {live.connected}.")
            if live.structured:
                print("Tool order: timer only at request, report only after timer call.")
                print(f"Status updates: {live.status_updates}. {live.request_output.summary()}")
            else:
                print(f"Status updates: {live.status_updates}. Pending model transcripts: {live.model_starts}. "
                      f"Non-interim fragments: {live.final_deltas}.")
            if live.timer:
                spoken = sum(reason == "model speech" for _, reason in live.skipped_starts)
                print(f"Starts: {live.starts}. Blank starts without timer: {len(live.skipped_starts)} "
                      f"(model speech: {spoken}). "
                      f"Changes including interrupted turns: {live.challenge_count()}.")
                for number, reason in live.skipped_starts:
                    print(f"Skipped start {number} - blank panel, no timer ({reason}).")
                print(f"Duplicate same-turn timer deliveries ignored: {live.repeated_deliveries}.")
                if live.structured:
                    print(f"Extra calls sharing the original timer: {live.shared_timers}.")
                    print(f"Extra calls receiving the existing elapsed result: {live.reused_results}.")
                    print(f"Extra reports discarded without scoring: {live.discarded_reports}.")
                    print(f"Most extra reports discarded in one turn: {live.peak_extra_reports}.")
                    print(f"Reports discarded between requests: {live.between.late_reports}.")
                print(f"Unrequested intervals excluded: {live.between.excluded}.")
            interrupted = live.interrupted_phase()
            if interrupted:
                print(f"Interrupted turn (excluded): {interrupted}.")
            if live.turns:
                passed, summary = report(live.turns, timer=live.timer, structured=live.structured)
                print(summary)
            else:
                passed = False
                print("G01/G02 not measured. No model turn completed.")
            if self.trial.cleanup_failure and self.trial.cleanup_failure != self.reason:
                print("Cleanup:", self.trial.cleanup_failure)
            print(f"Native video handoffs: {live.handoffs}. Replaced: {live.replaced}. "
                  f"Outbound video packets observed: {self.trial.packets}.")
            if (passed and self.trial.finished and self.trial.packets and not self.reason
                    and not self.trial.failure):
                print("Read-only #46 targets met. Review before accepting. No release qualification.")
                return 0
        elif self.handle is None and not self.reason and self.matches >= 8:
            print("Local panel and capture cleanup passed. No model connected. Live checks pending.")
            return 0
        print("BLOCKED:", self.reason or "Insufficient overlap, recognition or timing evidence")
        return 1


def prepare(vault, *, assisted, timed, structured):
    if not assisted and (not sys.stdin.isatty() or sys.stdin is not sys.__stdin__):
        raise Blocked("Use an interactive Windows console")
    print("Use the separate Gemini test key window. Do not paste a key into this console.", flush=True)
    prompt = QDialog()
    prompt.setWindowTitle("Gemini test key")
    prompt.setMinimumWidth(510)
    layout = QVBoxLayout(prompt)
    layout.setContentsMargins(24, 20, 24, 20)
    layout.setSpacing(14)
    layout.addWidget(QLabel("Gemini Live 1   /   Public panel only   /   Microphone off"))
    info = QLabel(f"Google may review free-tier content. {trial_limits(timed)} "
                  "Nothing connects until you approve sharing in the next window.")
    info.setWordWrap(True)
    layout.addWidget(info)
    if timed:
        allowed = "silence or Gemini speech alone" if structured else "silence only"
        notice = QLabel(f"Up to {MAX_REPLACEMENTS} replacements on a blank panel with no timer call "
                        f"({allowed}). A displayed change is never retried. "
                        "The fixed timer takes no arguments and reports only elapsed. "
                        "Only the video carries the words.")
        notice.setWordWrap(True)
        layout.addWidget(notice)
    if structured:
        report_notice = QLabel(
            "Live video may trigger replies. Only numbered requests can score. "
            "Before the first report, one extra timer call can share the same result without a restart. "
            "Only the first report can score. Extra reports are discarded "
            f"(up to {MAX_EXTRA_PER_TURN} per turn, {MAX_EXTRA_REPORTS} total). "
            "If no report arrived before idle, one late report is discarded. "
            "Receipts reveal no words or score.")
        report_notice.setWordWrap(True)
        layout.addWidget(report_notice)
    if assisted:
        when = (f"at least {REPORT_REVEAL_NS / 1e6:.0f} ms into each fixed wait"
                if structured else "during each pending task")
        note = QLabel("Assisted trial. After you click Share, this panel changes its own words "
                      f"{when}. Keep the window in front. Esc stops sharing.")
        note.setWordWrap(True)
        layout.addWidget(note)
    field = QLineEdit()
    field.setEchoMode(QLineEdit.EchoMode.Password)
    field.setPlaceholderText("Paste the Gemini API key here")
    field.setAccessibleName("Gemini API key")
    field.setClearButtonEnabled(True)
    layout.addWidget(field)
    hint = QLabel()
    hint.setWordWrap(True)
    layout.addWidget(hint)
    confirm = QCheckBox("I verified Free tier with no billing linked for this key.")
    layout.addWidget(confirm)
    buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Cancel)
    proceed = buttons.addButton("Continue to local preview", QDialogButtonBox.ButtonRole.AcceptRole)
    layout.addWidget(buttons)

    def check():
        warning = key_hint(field.text())
        hint.setText(warning or "Key received. Access has not been tested.")
        proceed.setEnabled(not warning and confirm.isChecked())

    field.textChanged.connect(lambda: confirm.setChecked(False))
    field.textChanged.connect(check)
    confirm.toggled.connect(check)
    buttons.accepted.connect(prompt.accept)
    buttons.rejected.connect(prompt.reject)
    check()
    field.setFocus()
    try:
        if (prompt.exec() != QDialog.DialogCode.Accepted or not confirm.isChecked()
                or key_hint(field.text())):
            raise Blocked("Cancelled before capture or authentication")
        return vault.store("gemini-rtc", field.text().strip().encode("ascii"))
    finally:
        field.clear()
        prompt.deleteLater()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="require interactive free-tier consent")
    parser.add_argument("--auto-change", action="store_true",
                        help="after Share, change only the public panel during each pending turn")
    parser.add_argument("--timer", action="store_true",
                        help="allow one fixed timer per assisted request")
    parser.add_argument("--report-pair", action="store_true",
                        help="score a direct two-word reply instead of speech in timed mode")
    args = parser.parse_args()
    if args.report_pair and not args.timer:
        parser.error("--report-pair requires --timer")
    if args.timer and not args.auto_change:
        parser.error("--timer requires --live and --auto-change")
    if args.auto_change and not args.live:
        parser.error("--auto-change requires --live and local consent")
    logging.disable(logging.CRITICAL)
    app = QApplication([sys.argv[0]])
    app.setQuitOnLastWindowClosed(False)
    screen = app.primaryScreen()
    scale = screen.devicePixelRatio()
    if len(app.screens()) != 1 or tuple(round(n * scale) for n in (
            screen.size().width(), screen.size().height())) != SIZE:
        raise Blocked("This trial requires a single 1920 x 1080 display")
    with TemporaryDirectory(prefix="panel-") as directory:
        vault = SecretVault(Path(directory) / "vault")
        modes = dict(assisted=args.auto_change, timed=args.timer, structured=args.report_pair)
        handle = prepare(vault, **modes) if args.live else None
        panel = Panel(vault, handle, **modes)
        print("Click Choose public window. Select only the Public word panel in the Windows picker.")
        print("Keep your pointer below the word panel. Esc or Stop ends the trial.", flush=True)
        panel.show()
        return app.exec()


if __name__ == "__main__":
    try:
        result = main()
    except Blocked as error:
        print("BLOCKED:", error)
        result = 1
    if "--live" in sys.argv and "--auto-change" not in sys.argv and sys.stdin.isatty():
        input("Trial ended. Press Enter to close this console.")
    raise SystemExit(result)
