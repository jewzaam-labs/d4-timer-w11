# D4 Timer — Diablo 4 Event Tracker for Windows 11

System tray app that alerts you ahead of World Boss, Helltide, and Legion events via audio + on-screen popup. Event data sourced from the [helltides.com](https://helltides.com) community API.

## Requirements

- Windows 11
- Python 3.11+

## Install

```powershell
python -m pip install git+https://github.com/jewzaam/d4-timer-w11
```

## Run

```powershell
pythonw -m d4_timer
```

> Use `pythonw` (not `python`) to avoid a console window opening alongside the tray icon.

## Auto-start on login (optional)

Open Settings from the tray menu and check **Start on login**. The app registers itself under `HKCU\...\Run` and will appear in Task Manager → Startup Apps where it can be disabled at any time.

## Development

```bash
git clone https://github.com/jewzaam/d4-timer-w11
cd d4-timer-w11
make install-dev
make run          # Start normally
make run-debug    # Start with debug logging
```

To suppress audio (popups still appear):

```bash
python3 -m d4_timer --quiet
```

## Features

- **System tray icon** — colored circle matching the window border; green when alerts are active, gray when muted or suppressed; left-click opens the countdown window
- **Countdown window** — borderless, always-on-top; colored border mirrors the tray icon (green = live, gray = muted/suppressed); drag to reposition; right-click for context menu; Helltide shows active/countdown state
- **Alerts** — configurable lead time per event type (1–240 min); audio beep + dismissable popup
- **Mute** — tray and context menu checkmark item; icon and border turn gray
- **Game detection** — optional suppression of alerts when Diablo IV is not running (Settings → "Only alert while Diablo IV is running"); icon and border turn gray when suppressed
- **Settings** — per-event alert lead time, enabled toggle, window/alert background color, alert tone frequency (100–8000 Hz) with live test button, auto-dismiss, game detection toggle
- **Persistence** — window positions, colors, and all settings saved to `%APPDATA%\d4-timer\settings.json`
- **License** — GPL-3.0-or-later

## Development

| Target | Description |
|--------|-------------|
| `make install-dev` | Install package and dev dependencies |
| `make check` | Full read-only gate (default): format check, lint, typecheck, tests, coverage |
| `make test-unit` | Run unit tests |
| `make test-coverage` | Coverage report (gate: ≥80%) |
| `make test-lint` | flake8 |
| `make test-format` | black `--check` (`make format` rewrites files) |
| `make test-typecheck` | mypy |

Targets install into a local `.venv`. See [TEST_PLAN.md](TEST_PLAN.md) for the manual test plan.

## Architecture

- **Main thread:** tkinter `mainloop()` + 1-second tick for UI updates and alert checks
- **Poll thread:** daemon thread, fetches API on startup then every 10 minutes with exponential backoff on failure
- **Tray thread:** pystray event loop; all callbacks dispatched to main thread via `root.after()`
- No binary assets — icon and audio generated at runtime
