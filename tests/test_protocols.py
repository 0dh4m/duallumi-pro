"""Byte-level tests for the BLE frames. No Bluetooth adapter is needed."""

import datetime
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from protocol_elk import ElkProtocol
from protocol_keepsmile import KeepsmileProtocol


class ElkFrames(unittest.TestCase):
    def test_power(self):
        self.assertEqual(ElkProtocol.get_power_cmd(True).hex(), "7e0704ff00010201ef")
        self.assertEqual(ElkProtocol.get_power_cmd(False).hex(), "7e07040000000201ef")

    def test_color_channels_are_limited_to_one_byte(self):
        self.assertEqual(ElkProtocol.get_color_cmd(300, -5, 16).hex(), "7e070503ff00100aef")

    def test_brightness_stays_between_1_and_100(self):
        self.assertEqual(ElkProtocol.get_brightness_cmd(0)[3], 1)
        self.assertEqual(ElkProtocol.get_brightness_cmd(250)[3], 100)

    def test_color_temperature_runs_from_warm_to_cold(self):
        self.assertEqual(tuple(ElkProtocol.get_color_temp_cmd(2000)[4:6]), (255, 0))
        self.assertEqual(tuple(ElkProtocol.get_color_temp_cmd(6500)[4:6]), (0, 255))

    def test_time_sync_counts_sunday_as_7(self):
        sunday = datetime.datetime(2026, 12, 27, 23, 59, 58)
        self.assertEqual(ElkProtocol.get_time_sync_cmd(sunday).hex(), "7e0083173b3a0700ef")

    def test_hardware_timer(self):
        self.assertEqual(ElkProtocol.get_hardware_timer_cmd(7, 30, True).hex(), "7e0082071e0000feef")
        self.assertEqual(ElkProtocol.get_hardware_timer_cmd(7, 30, False)[6], 1)


class KeepsmileFrames(unittest.TestCase):
    def test_power_sends_both_known_frames(self):
        self.assertEqual([frame.hex() for frame in KeepsmileProtocol.get_power_cmds(True)], ["7e0404f00001ff00ef", "5bf001b5"])
        self.assertEqual([frame.hex() for frame in KeepsmileProtocol.get_power_cmds(False)], ["7e0404000000ff00ef", "5b0f01b5"])

    def test_effect_and_speed_are_limited(self):
        frame = KeepsmileProtocol.get_native_effect_cmd(0xFF, 500)
        self.assertEqual((frame[3], frame[4]), (0x8A, 100))


class Framing(unittest.TestCase):
    def test_every_7e_frame_is_closed_with_ef(self):
        frames = [
            ElkProtocol.get_power_cmd(True),
            ElkProtocol.get_brightness_cmd(50),
            ElkProtocol.get_color_cmd(1, 2, 3),
            ElkProtocol.get_color_temp_cmd(4000),
            ElkProtocol.get_effect_cmd(0x80),
            ElkProtocol.get_native_effect_cmd(0x80),
            ElkProtocol.get_speed_cmd(50),
            ElkProtocol.get_time_sync_cmd(),
            ElkProtocol.get_hardware_timer_cmd(0, 0),
            KeepsmileProtocol.get_brightness_cmd(50),
            KeepsmileProtocol.get_color_cmd(1, 2, 3),
            KeepsmileProtocol.get_native_effect_cmd(0x82),
        ]
        for frame in frames:
            self.assertEqual((frame[0], frame[-1]), (0x7E, 0xEF), frame.hex())


if __name__ == "__main__":
    unittest.main()
