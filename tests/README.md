# Tests

Run with `make test-unit`; `make test-coverage` enforces the 80% gate configured in `pyproject.toml`.

The tests never touch the real registry Run key, play sound, open a window or tray icon, call the
network or spawn processes: `conftest.py` blocks `subprocess.run`, `requests.get` and the `winreg`
write functions, and points `APPDATA` at a temporary directory. Fake the layer below the code under
test instead.

## Areas excluded from the coverage gate

`[tool.coverage.run] omit` in `pyproject.toml` excludes these because they need a display, a tray or
the Windows registry. Revisit when a headless fake for the layer exists.

| Module | Why excluded |
|--------|--------------|
| `d4_timer/ui/*` | tkinter windows need a display; no withdrawn-root widget tests yet |
| `d4_timer/tray.py` | pystray needs the Windows notification area |
| `d4_timer/startup.py` | writes the `HKCU\...\Run` registry key |
| `d4_timer/__main__.py` | argument parsing plus starting the app; no CLI tests yet |
| `d4_timer/controller.py` | wires the above together; the tick, process-check and quit paths are tested in `test_controller.py` with fakes, but the module stays omitted from the percentage |
