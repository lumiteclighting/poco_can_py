"""Byte-level checks against Poco-CAN-protocol.md and the firmware (PocoProprietaryCAN.cpp), no hardware needed."""

import pytest

from poco_can.poco_can_protocol import (
    VSwAction,
    decode_outch_status,
    encode_enumerate_request,
    encode_outch_pli_t2p,
    encode_vsw_delta_brightness,
    encode_vsw_pocofx_start,
    encode_vsw_simple_action,
    encode_vsw_state_query,
)

HEADER = bytes((0xE8, 0x9D))


def test_state_query_is_action_255_not_the_toggling_default():
    # Action 0 is "Default" (typically Toggle). Polling state must use 255 ("No Action").
    assert VSwAction.DEFAULT == 0 and VSwAction.NO_ACTION == 255
    assert encode_vsw_state_query(7) == HEADER + bytes((0x01, 255, 7, 0xFF, 0xFF, 0xFF))


def test_simple_action_layout():
    assert encode_vsw_simple_action(5, VSwAction.ON) == HEADER + bytes((0x01, 2, 5, 0xFF, 0xFF, 0xFF))


@pytest.mark.parametrize("switch", [0, 2, 3, 10, 31])
def test_pocofx_start_keeps_the_switch_id(switch):
    # was `switch_id & 0xFD`, which turned switch 10 into 8 and 2 into 0
    assert encode_vsw_pocofx_start(switch, 130)[3:6] == bytes((6, switch, 130))


@pytest.mark.parametrize("pattern", [4, 5, 128, 129, 130, 131, 132, 133])
def test_t2p_keeps_the_pattern_id(pattern):
    # was `pattern & 0xFD`, which turned 130 "High Seas" into 128 and 131 into 129
    assert encode_outch_pli_t2p(1, pattern)[-2] == pattern


def test_status_not_available_is_none_not_51_volts():
    na = decode_outch_status(HEADER + bytes((32, 4, 3, 1, 0xFF, 0xFF)))
    assert na["input_voltage_mv"] is None and na["current_ma"] is None
    ok = decode_outch_status(HEADER + bytes((32, 4, 3, 1, 60, 5)))
    assert ok["input_voltage_mv"] == 12000 and ok["current_ma"] == 500


@pytest.mark.parametrize("delta,byte", [(32, 32), (0, 0), (-1, 0xFF), (-5, 0xFB), (-128, 0x80), (127, 0x7F), (300, 0x7F), (-300, 0x80)])
def test_vsw_delta_brightness_is_signed_8_bit(delta, byte):
    # raised struct.error for every negative delta (the "dim down" case)
    assert encode_vsw_delta_brightness(2, delta) == HEADER + bytes((0x06, 5, 2, byte, 0xFF, 0xFF))


def test_enumerate_request_default_matches_what_a_poco_broadcasts_and_send_command_is_explicit():
    assert encode_enumerate_request() == bytes.fromhex("E89D8000FFFFFFFF")
    assert encode_enumerate_request(send_command=3)[4] == 0xF3  # reboot: only when asked for
    with pytest.raises(ValueError):
        encode_enumerate_request(send_command=16)
