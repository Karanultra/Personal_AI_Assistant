"""
Voice Engine for Universal Agentic Personal AI Assistant.
Provides asynchronous Speech-to-Text (STT) and Text-to-Speech (TTS)
with dedicated background threading, wake-word activation, and continuous conversation.
"""

import queue
import re
import sys
import threading
import time
from typing import Any, Dict, List, Optional

from PySide6.QtCore import QObject, Signal

from config import config

# Safe SpeechRecognition import
try:
    import speech_recognition as sr
except ImportError:
    sr = None

# Safe pyttsx3 import
try:
    import pyttsx3
except ImportError:
    pyttsx3 = None


class VoiceSignals(QObject):
    """Qt signals for real-time voice feedback."""
    # STT Signals
    stt_listening_started = Signal()
    stt_listening_stopped = Signal()
    stt_recognized = Signal(str)
    stt_wake_word_triggered = Signal(str)
    stt_stop_listening_triggered = Signal()
    stt_error = Signal(str)
    stt_status = Signal(str)
    
    # TTS Signals
    tts_started = Signal(str)
    tts_finished = Signal()
    tts_error = Signal(str)


class TTSEngine(threading.Thread):
    """
    Dedicated background Text-to-Speech worker thread.
    Uses pyttsx3 with a queue to avoid COM threading deadlocks.
    """

    def __init__(self, signals: VoiceSignals):
        super().__init__(daemon=True, name="TTS-Worker")
        self.signals = signals
        self._queue: queue.Queue = queue.Queue()
        self._running = True
        self._engine = None
        self._current_voice_id = config.tts_voice_id
        self._current_rate = config.tts_rate
        self._current_volume = config.tts_volume
        self._enabled = config.tts_enabled
        self._is_speaking = False

    @property
    def is_speaking(self) -> bool:
        return self._is_speaking

    def run(self) -> None:
        """Main TTS worker loop."""
        if not pyttsx3:
            print("[TTS] pyttsx3 is not installed.")
            return

        try:
            if sys.platform == "win32":
                try:
                    import pythoncom
                    pythoncom.CoInitialize()
                except Exception:
                    pass
            self._engine = pyttsx3.init()
            self._apply_settings()
        except Exception as e:
            print(f"[TTS] Engine initialization failed: {e}")
            self.signals.tts_error.emit(str(e))
            return

        while self._running:
            try:
                item = self._queue.get(timeout=0.2)
                if item is None:
                    break

                text, interrupt = item

                if not self._enabled or not text or not text.strip():
                    self._queue.task_done()
                    continue

                clean_text = self._clean_text_for_speech(text)
                if not clean_text:
                    self._queue.task_done()
                    continue

                self._is_speaking = True
                self.signals.tts_started.emit(clean_text)
                try:
                    self._apply_settings()
                    self._engine.say(clean_text)
                    self._engine.runAndWait()
                except Exception as e:
                    print(f"[TTS] Error during speech synthesis: {e}")
                    self.signals.tts_error.emit(str(e))
                finally:
                    self._is_speaking = False
                    self.signals.tts_finished.emit()
                    self._queue.task_done()

            except queue.Empty:
                continue
            except Exception as e:
                print(f"[TTS] Unexpected worker loop error: {e}")

    def _clean_text_for_speech(self, text: str) -> str:
        """Strip markdown syntax, code blocks, emojis, and URLs for natural speech."""
        t = re.sub(r"```[\s\S]*?```", " [code block omitted] ", text)
        t = re.sub(r"`([^`]+)`", r"\1", t)
        t = re.sub(r"[*_#~>]", "", t)
        t = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", t)
        t = re.sub(r"https?://\S+", "link", t)
        t = re.sub(r"[\U00010000-\U0010ffff]", "", t)
        t = re.sub(r"\s+", " ", t).strip()
        return t

    def _apply_settings(self) -> None:
        if not self._engine:
            return
        try:
            self._engine.setProperty("rate", self._current_rate)
            self._engine.setProperty("volume", self._current_volume)
            if self._current_voice_id:
                self._engine.setProperty("voice", self._current_voice_id)
        except Exception:
            pass

    def speak(self, text: str, interrupt: bool = False) -> None:
        if not self._enabled or not text:
            return
        if interrupt:
            self.stop()
        self._queue.put((text, interrupt))

    def stop(self) -> None:
        while not self._queue.empty():
            try:
                self._queue.get_nowait()
                self._queue.task_done()
            except Exception:
                break
        if self._engine:
            try:
                self._engine.stop()
            except Exception:
                pass
        self._is_speaking = False

    def set_enabled(self, enabled: bool) -> None:
        self._enabled = enabled
        config.set("tts_enabled", enabled)

    def set_rate(self, rate: int) -> None:
        self._current_rate = rate
        config.set("tts_rate", rate)

    def set_volume(self, volume: float) -> None:
        self._current_volume = volume
        config.set("tts_volume", volume)

    def set_voice(self, voice_id: str) -> None:
        self._current_voice_id = voice_id
        config.set("tts_voice_id", voice_id)


class STTEngine:
    """
    Speech-to-Text Manager using SpeechRecognition and PyAudio.
    Supports continuous background listening with wake word detection.
    """

    def __init__(self, signals: VoiceSignals, tts_engine: Optional[TTSEngine] = None):
        self.signals = signals
        self.tts = tts_engine
        self.recognizer = sr.Recognizer() if sr else None
        self._is_listening = False
        self._continuous_thread = None
        self._stop_event = threading.Event()
        self.is_active_session = True

        if self.recognizer:
            self.recognizer.energy_threshold = config.get("stt_energy_threshold", 250)
            self.recognizer.dynamic_energy_threshold = True
            self.recognizer.dynamic_energy_adjustment_damping = 0.20
            self.recognizer.dynamic_energy_ratio = 1.3
            self.recognizer.pause_threshold = 0.45       # Ultra-fast response after speaking stops (0.45s)
            self.recognizer.phrase_threshold = 0.15      # Immediate capture on speech start
            self.recognizer.non_speaking_duration = 0.30 # Minimal pre/post silence pad

    @property
    def is_listening(self) -> bool:
        return self._is_listening

    def start_listening(self, continuous: bool = False) -> bool:
        """Start listening for speech input on a background thread."""
        if not sr:
            self.signals.stt_error.emit("SpeechRecognition library is not installed.")
            return False

        if self._is_listening:
            return True

        self._stop_event.clear()
        self._is_listening = True
        self.signals.stt_listening_started.emit()

        if continuous:
            self._continuous_thread = threading.Thread(
                target=self._continuous_listen_loop,
                daemon=True,
                name="STT-Continuous-Worker"
            )
            self._continuous_thread.start()
        else:
            threading.Thread(
                target=self._single_listen_worker,
                daemon=True,
                name="STT-Single-Worker"
            ).start()

        return True

    def stop_listening(self) -> None:
        """Stop listening for speech."""
        self._stop_event.set()
        self._is_listening = False
        self.signals.stt_listening_stopped.emit()

    def _single_listen_worker(self) -> None:
        """Record and transcribe a single speech command."""
        try:
            with sr.Microphone() as source:
                self.signals.stt_status.emit("Listening... Speak now.")
                self.recognizer.adjust_for_ambient_noise(source, duration=0.15)

                try:
                    audio = self.recognizer.listen(source, timeout=5.0, phrase_time_limit=8.0)
                    self.signals.stt_status.emit("Transcribing audio...")
                    text = self._recognize_audio(audio)
                    if text and text.strip():
                        self.signals.stt_status.emit(f"Recognized: '{text}'")
                        self.signals.stt_recognized.emit(text.strip())
                    else:
                        self.signals.stt_error.emit("Could not understand speech.")
                except sr.WaitTimeoutError:
                    self.signals.stt_status.emit("Listening timed out.")
        except Exception as e:
            print(f"[STT Error] {e}")
            self.signals.stt_error.emit(f"Mic error: {e}")
        finally:
            self._is_listening = False
            self.signals.stt_listening_stopped.emit()

    def _async_transcribe_and_emit(self, audio: Any) -> None:
        """Asynchronously transcribe captured audio on a separate thread to prevent loop blocking."""
        try:
            text = self._recognize_audio(audio)
            if text and len(text.strip()) > 1:
                self.signals.stt_recognized.emit(text.strip())
        except Exception as e:
            print(f"[STT Transcription Error] {e}")

    def _continuous_listen_loop(self) -> None:
        """Continuously listen for spoken commands with zero gap."""
        try:
            with sr.Microphone() as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.2)
                while not self._stop_event.is_set():
                    # Brief wait while assistant is actively speaking through speakers
                    if self.tts and self.tts.is_speaking:
                        time.sleep(0.08)
                        continue

                    try:
                        audio = self.recognizer.listen(source, timeout=1.5, phrase_time_limit=8.0)
                        
                        # Double-check TTS didn't start while recording
                        if self.tts and self.tts.is_speaking:
                            continue

                        # Asynchronously transcribe so recognizer immediately listens to next command
                        threading.Thread(
                            target=self._async_transcribe_and_emit,
                            args=(audio,),
                            daemon=True
                        ).start()

                    except sr.WaitTimeoutError:
                        continue
                    except Exception:
                        if not self._stop_event.is_set():
                            time.sleep(0.08)
        except Exception as e:
            self.signals.stt_error.emit(f"Continuous mic error: {e}")
        finally:
            self._is_listening = False
            self.signals.stt_listening_stopped.emit()

    def _recognize_audio(self, audio: Any) -> Optional[str]:
        if not self.recognizer or not audio:
            return None
        try:
            return self.recognizer.recognize_google(audio)
        except Exception:
            return None


class VoiceManager:
    """Unified coordinator for STT and TTS engines."""

    def __init__(self):
        self.signals = VoiceSignals()
        self.tts = TTSEngine(self.signals)
        self.tts.start()
        self.stt = STTEngine(self.signals, tts_engine=self.tts)

    @property
    def is_listening(self) -> bool:
        return self.stt.is_listening

    def start_listening(self, continuous: bool = False) -> bool:
        return self.stt.start_listening(continuous=continuous)

    def stop_listening(self) -> None:
        self.stt.stop_listening()

    def speak(self, text: str, interrupt: bool = False) -> None:
        self.tts.speak(text, interrupt)

    def stop_speaking(self) -> None:
        self.tts.stop()


# Global VoiceManager singleton
voice_manager = VoiceManager()
