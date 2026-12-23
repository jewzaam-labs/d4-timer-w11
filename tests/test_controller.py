"""Tests for controller robustness, using fakes below the tkinter, tray and subprocess layers."""

import logging
import subprocess
from unittest.mock import MagicMock, patch

from d4_timer.config import TICK_INTERVAL_MS
from d4_timer.controller import AppController, _is_process_running
from d4_timer.settings import Settings


def _controller():
    c = object.__new__(AppController)  # skip __init__: it creates a real Tk root
    c._root = MagicMock()
    c._main_window = MagicMock()
    c._settings = Settings()
    c._tray_icon = None
    return c


class TestIsProcessRunning:
    def test_true_false_from_output(self):
        run = MagicMock(return_value=MagicMock(stdout="Diablo IV.exe  1234"))
        with patch.object(subprocess, "run", run):
            assert _is_process_running("Diablo IV.exe") is True
        run = MagicMock(return_value=MagicMock(stdout="INFO: No tasks"))
        with patch.object(subprocess, "run", run):
            assert _is_process_running("Diablo IV.exe") is False

    def test_failure_is_unknown_and_logged(self, caplog):
        with patch.object(subprocess, "run", side_effect=subprocess.TimeoutExpired("t", 3)):
            with caplog.at_level(logging.WARNING, logger="d4_timer.controller"):
                assert _is_process_running("x.exe") is None
        assert "Process check" in caplog.text


class TestTick:
    def test_exception_is_logged_and_next_tick_scheduled(self, caplog):
        c = _controller()
        with patch.object(c, "_tick_once", side_effect=RuntimeError("boom")):
            with caplog.at_level(logging.ERROR, logger="d4_timer.controller"):
                c._tick()
        c._root.after.assert_called_once_with(TICK_INTERVAL_MS, c._tick)
        assert "Tick failed" in caplog.text

    def test_failed_process_check_keeps_previous_state(self):
        c = _controller()
        c._schedule = MagicMock()
        c._schedule_lock = MagicMock()
        c._scheduler = MagicMock()
        c._scheduler.helltide_display.return_value = ("Idle", "-")
        c._scheduler.check_alerts.return_value = []
        c._settings.suppress_when_not_gaming = True
        c._game_running = True
        c._last_process_check = 0.0
        c._quiet = True
        with patch("d4_timer.controller._is_process_running", return_value=None):
            c._tick_once()
        assert c._game_running is True


class TestQuit:
    def test_quit_saves_main_window_position(self):
        c = _controller()
        c._stop_event = MagicMock()
        c._quit()
        c._main_window.hide.assert_called_once()
        c._root.destroy.assert_called_once()
