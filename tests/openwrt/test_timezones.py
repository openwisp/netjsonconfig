import ast
import inspect
import unittest

from netjsonconfig.backends.openwrt import timezones


class TestTimezones(unittest.TestCase):
    def test_entries_are_tuples(self):
        # a set literal is unpacked in hash order, which differs per process
        tree = ast.parse(inspect.getsource(timezones))
        sets = [node.lineno for node in ast.walk(tree) if isinstance(node, ast.Set)]
        self.assertEqual(sets, [])
        self.assertIn("Asia/Qostanay", timezones.timezones)
        self.assertEqual(
            timezones.timezones["Europe/Kyiv"], "EET-2EEST,M3.5.0/3,M10.5.0/4"
        )

    def test_russian_timezones_without_dst(self):
        # Russia abolished DST in 2011 and moved to permanent standard time in 2014
        tz = timezones.timezones
        self.assertEqual(tz["Europe/Moscow"], "MSK-3")
        self.assertEqual(tz["Asia/Vladivostok"], "<+10>-10")
        self.assertEqual(tz["Asia/Krasnoyarsk"], "<+07>-7")
        self.assertEqual(tz["Europe/Volgograd"], "MSK-3")
        for name in ("Asia/Magadan", "Asia/Novosibirsk", "Europe/Samara"):
            self.assertNotIn(",M3.5.0", tz[name])
        self.assertEqual(tz["Asia/Magadan"], "<+11>-11")
        self.assertEqual(tz["Asia/Novosibirsk"], "<+07>-7")
        self.assertEqual(tz["Europe/Samara"], "<+04>-4")

    def test_new_timezones(self):
        self.assertEqual(
            timezones.timezones["America/Ciudad Juarez"],
            "MST7MDT,M3.2.0,M11.1.0",
        )
        self.assertEqual(timezones.timezones["America/Coyhaique"], "<-03>3")
        self.assertIn("America/Coyhaique", timezones.timezones)

    def test_legacy_posix_strings_still_convert_back(self):
        self.assertEqual(
            timezones.timezones_reversed["HAST10HADT,M3.2.0,M11.1.0"],
            "America/Adak",
        )

    def test_legacy_duplicates_keep_utc_offset(self):
        rev = timezones.timezones_reversed
        tz = timezones.timezones
        mazatlan = rev["MST7MDT,M4.1.0,M10.5.0"]
        self.assertEqual(mazatlan, "America/Mazatlan")
        self.assertTrue(tz[mazatlan].startswith("MST7"))
        boa_vista = rev["AMT4"]
        self.assertEqual(boa_vista, "America/Boa Vista")
        self.assertEqual(tz[boa_vista], "<-04>4")

    def test_morocco_permanent_utc(self):
        # tzdata 2026c: Morocco and Western Sahara moved to permanent UTC
        for zone in ("Africa/Casablanca", "Africa/El Aaiun"):
            with self.subTest(zone=zone):
                self.assertEqual(timezones.timezones[zone], "<+00>0")

    def test_chisinau_current_transitions(self):
        # tzdata 2026a corrected the Chisinau transition times
        self.assertEqual(
            timezones.timezones["Europe/Chisinau"], "EET-2EEST,M3.5.0/3,M10.5.0/4"
        )

    def test_old_kaliningrad_minsk_string_keeps_offset(self):
        # Kaliningrad and Minsk shared this string before they dropped DST;
        # Chisinau still observes EET/EEST, so the device keeps its time
        rev = timezones.timezones_reversed
        zone = rev["EET-2EEST,M3.5.0,M10.5.0/3"]
        self.assertEqual(zone, "Europe/Chisinau")
        self.assertTrue(timezones.timezones[zone].startswith("EET-2EEST"))
