# Changelog

## 0.2.0
- Now installable: `pip install "git+https://github.com/lumiteclighting/poco_can_py@v0.2.0"` (extras: `gui`, `dev`).
- **Fix: state polling toggled the light.** `VSwAction.NO_ACTION` was 0, which the Poco treats as "Default" (typically
  Toggle), so `encode_vsw_state_query()` / `query_switch_state()` toggled the switch they polled. "No Action" is 255
  (protocol doc, firmware `VSWITCH_ACT_NONE`). `VSwAction.DEFAULT = 0` is new; `NO_ACTION` is now 255.
- **Fix: `encode_vsw_pocofx_start()` changed the switch ID** (`switch_id & 0xFD`: 10 became 8, 2 became 0).
- **Fix: `encode_outch_pli_t2p()` changed pattern IDs** (`pattern & 0xFD`: 130 "High Seas" became 128, 131 became 129).
  Both now clamp to 253 instead.
- **Behaviour change: `decode_outch_status()`** returns `None` for `input_voltage_mv` / `current_ma` when the Poco reports
  0xFF ("not available") instead of 51000 mV / 25500 mA. The Level 0 example GUI shows "n/a".
- **Fix: `encode_vsw_delta_brightness()` raised `struct.error` for negative deltas**; it now sends the signed 8-bit value.
- `encode_enumerate_request(flags=0, send_command=15)` can now carry the Send Command (expander on/off, reboot); the
  default is unchanged on the wire for a broadcast (`E8 9D 80 00 FF FF FF FF`).
- Tests: byte-level checks against the protocol doc (`tests/test_vsw_and_status.py`); the stale PocoFx-start test now
  expects the current layout (action, switch, PocoFx id).
