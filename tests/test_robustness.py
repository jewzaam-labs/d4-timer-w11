"""Regression tests for malformed input handling in settings, api and audio."""

import json
import logging
from unittest.mock import MagicMock, patch

import pytest

import d4_timer.audio as audio_module
from d4_timer.api import parse_schedule
from d4_timer.config import DEFAULT_ALERT_MINUTES, DEFAULT_ENABLED
from d4_timer.settings import load_settings


def _load(tmp_path, data):
    p = tmp_path / "settings.json"
    p.write_text(json.dumps(data))
    return load_settings(p)


class TestLoadSettingsMalformed:
    @pytest.mark.parametrize("bad", [[], "x", 5, True])
    def test_non_dict_alert_minutes_gives_defaults(self, tmp_path, bad):
        assert _load(tmp_path, {"alert_minutes": bad}).alert_minutes == DEFAULT_ALERT_MINUTES

    @pytest.mark.parametrize("bad", [[], "x", 5, True])
    def test_non_dict_enabled_gives_defaults(self, tmp_path, bad):
        assert _load(tmp_path, {"enabled": bad}).enabled == DEFAULT_ENABLED

    @pytest.mark.parametrize("bad", [float("nan"), float("inf"), True, "7", [1]])
    def test_bad_position_is_none(self, tmp_path, bad):
        p = tmp_path / "settings.json"
        p.write_text(json.dumps({"window_x": bad}))  # json.dumps emits NaN/Infinity
        assert load_settings(p).window_x is None

    def test_bool_is_not_a_valid_alert_minute(self, tmp_path):
        s = _load(tmp_path, {"alert_minutes": {"world_boss": True}})
        assert s.alert_minutes["world_boss"] == DEFAULT_ALERT_MINUTES["world_boss"]

    def test_string_false_is_not_true(self, tmp_path):
        s = _load(tmp_path, {"mute_all": "false", "run_on_startup": "false"})
        assert s.mute_all is False and s.run_on_startup is False


class TestParseScheduleMalformed:
    def test_skips_non_dict_items_and_keeps_good_ones(self):
        data = {
            "world_boss": ["x", None, 3, {"timestamp": 100, "boss": "B", "zone": [{"name": "Z"}]}]
        }
        wb = parse_schedule(data).world_boss
        assert [(e.timestamp, e.boss_name, e.zone_name) for e in wb] == [(100, "B", "Z")]

    def test_non_list_container_is_ignored(self):
        s = parse_schedule({"world_boss": {"a": 1}, "helltide": 5, "legion": "x"})
        assert (s.world_boss, s.helltide, s.legion) == ([], [], [])

    def test_infinite_timestamp_is_skipped(self):
        data = {"helltide": [{"timestamp": float("inf")}, {"timestamp": 5}]}
        assert [e.timestamp for e in parse_schedule(data).helltide] == [5]


class TestAudioDegrades:
    def setup_method(self):
        audio_module.reset_cache()

    def test_missing_pygame_returns_none(self):
        with patch.object(audio_module, "pygame", None):
            assert audio_module.generate_alert_sound() is None
            audio_module.play_alert()  # must not raise

    def test_uninitialised_mixer_is_logged(self, caplog):
        mock_pygame = MagicMock()
        mock_pygame.mixer.get_init.return_value = None
        with patch.object(audio_module, "pygame", mock_pygame):
            audio_module._initialized = True
            with caplog.at_level(logging.WARNING, logger="d4_timer.audio"):
                assert audio_module.generate_alert_sound() is None
        assert "not initialized" in caplog.text
