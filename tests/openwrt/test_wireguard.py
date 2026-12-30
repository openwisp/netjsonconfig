import unittest

from netjsonconfig import OpenWrt
from netjsonconfig.exceptions import ValidationError
from netjsonconfig.utils import _TabsMixin


class TestWireguard(unittest.TestCase, _TabsMixin):
    maxDiff = None

    def test_render_wireguard_interface(self):
        o = OpenWrt(
            {
                "interfaces": [
                    {
                        "name": "wg0",
                        "type": "wireguard",
                        "private_key": "sGQitlaWF8LJjmNJOPoQkm9BVAtMtdfwpFT6zLSixlQ=",
                        "port": 51820,
                        "mtu": 1420,
                        "nohostroute": False,
                        "fwmark": "",
                        "addresses": [
                            {
                                "proto": "static",
                                "family": "ipv4",
                                "address": "10.0.0.3",
                                "mask": 24,
                            }
                        ],
                    }
                ]
            }
        )
        expected = self._tabs("""package network

config interface 'wg0'
    list addresses '10.0.0.3/24'
    option listen_port '51820'
    option mtu '1420'
    option nohostroute '0'
    option private_key 'sGQitlaWF8LJjmNJOPoQkm9BVAtMtdfwpFT6zLSixlQ='
    option proto 'wireguard'
""")
        self.assertEqual(o.render(), expected)

    def test_parse_wireguard_interface(self):
        native = self._tabs("""package network

config interface 'wg0'
    list addresses '10.0.0.3/24'
    option listen_port '51820'
    option mtu '1420'
    option nohostroute '0'
    option private_key 'sGQitlaWF8LJjmNJOPoQkm9BVAtMtdfwpFT6zLSixlQ='
    option proto 'wireguard'
""")
        expected = {
            "interfaces": [
                {
                    "name": "wg0",
                    "type": "wireguard",
                    "private_key": "sGQitlaWF8LJjmNJOPoQkm9BVAtMtdfwpFT6zLSixlQ=",
                    "port": 51820,
                    "mtu": 1420,
                    "nohostroute": False,
                    "addresses": [
                        {
                            "proto": "static",
                            "family": "ipv4",
                            "address": "10.0.0.3",
                            "mask": 24,
                        }
                    ],
                }
            ]
        }
        o = OpenWrt(native=native)
        self.assertEqual(o.config, expected)

    def test_render_wireguard_interface_with_variables(self):
        o = OpenWrt(
            {
                "interfaces": [
                    {
                        "name": "wg0",
                        "type": "wireguard",
                        "private_key": "{{private_key}}",
                        "port": 51820,
                        "mtu": 1420,
                        "nohostroute": False,
                        "fwmark": "",
                        "addresses": [
                            {
                                "proto": "static",
                                "family": "ipv4",
                                "address": "{{ip_address_8097b09be57a4b278e2ef2ea9ea809f3}}",
                                "mask": 32,
                            }
                        ],
                    }
                ]
            },
            context={
                "private_key": "sGQitlaWF8LJjmNJOPoQkm9BVAtMtdfwpFT6zLSixlQ=",
                "ip_address_8097b09be57a4b278e2ef2ea9ea809f3": "10.0.0.3",
            },
        )
        expected = self._tabs("""package network

config interface 'wg0'
    list addresses '10.0.0.3/32'
    option listen_port '51820'
    option mtu '1420'
    option nohostroute '0'
    option private_key 'sGQitlaWF8LJjmNJOPoQkm9BVAtMtdfwpFT6zLSixlQ='
    option proto 'wireguard'
""")
        self.assertEqual(o.render(), expected)

    def test_wireguard_mask_variable(self):
        with self.subTest("Validate WireGuard mask variable"):
            o = OpenWrt(
                {
                    "interfaces": [
                        {
                            "name": "wg0",
                            "type": "wireguard",
                            "private_key": "sGQitlaWF8LJjmNJOPoQkm9BVAtMtdfwpFT6zLSixlQ=",
                            "port": 51820,
                            "addresses": [
                                {
                                    "proto": "static",
                                    "family": "ipv4",
                                    "address": "10.0.0.3",
                                    "mask": "{{ mask }}",
                                }
                            ],
                        }
                    ]
                }
            )
            o.validate()

        with self.subTest("Render WireGuard IPv4 with mask variable"):
            o = OpenWrt(
                {
                    "interfaces": [
                        {
                            "name": "wg0",
                            "type": "wireguard",
                            "private_key": "sGQitlaWF8LJjmNJOPoQkm9BVAtMtdfwpFT6zLSixlQ=",
                            "port": 51820,
                            "addresses": [
                                {
                                    "proto": "static",
                                    "family": "ipv4",
                                    "address": "10.0.0.3",
                                    "mask": "{{ mask }}",
                                }
                            ],
                        }
                    ]
                },
                context={"mask": "32"},
            )
            expected = self._tabs("""package network

config interface 'wg0'
    list addresses '10.0.0.3/32'
    option listen_port '51820'
    option private_key 'sGQitlaWF8LJjmNJOPoQkm9BVAtMtdfwpFT6zLSixlQ='
    option proto 'wireguard'
""")
            self.assertEqual(o.render(), expected)

        with self.subTest("Render WireGuard IPv6 with mask variable"):
            o = OpenWrt(
                {
                    "interfaces": [
                        {
                            "name": "wg0",
                            "type": "wireguard",
                            "private_key": "sGQitlaWF8LJjmNJOPoQkm9BVAtMtdfwpFT6zLSixlQ=",
                            "port": 51820,
                            "addresses": [
                                {
                                    "proto": "static",
                                    "family": "ipv6",
                                    "address": "fd00::1",
                                    "mask": "{{ mask }}",
                                }
                            ],
                        }
                    ]
                },
                context={"mask": "128"},
            )
            expected = self._tabs("""package network

config interface 'wg0'
    list addresses 'fd00::1/128'
    option listen_port '51820'
    option private_key 'sGQitlaWF8LJjmNJOPoQkm9BVAtMtdfwpFT6zLSixlQ='
    option proto 'wireguard'
""")
            self.assertEqual(o.render(), expected)

        with self.subTest("Reject invalid WireGuard masks"):
            for family, address, invalid_mask in (
                ("ipv4", "10.0.0.3", 7),
                ("ipv4", "10.0.0.3", 33),
                ("ipv4", "10.0.0.3", ""),
                ("ipv4", "10.0.0.3", "bogus"),
                ("ipv4", "10.0.0.3", "32'\noption disabled '1"),
                ("ipv4", "10.0.0.3", "32\n"),
                ("ipv4", "10.0.0.3", "7"),
                ("ipv4", "10.0.0.3", "33"),
                ("ipv6", "fd00::1", 3),
                ("ipv6", "fd00::1", 129),
                ("ipv6", "fd00::1", ""),
                ("ipv6", "fd00::1", "bogus"),
                ("ipv6", "fd00::1", "128'\noption disabled '1"),
                ("ipv6", "fd00::1", "128\n"),
                ("ipv6", "fd00::1", "3"),
                ("ipv6", "fd00::1", "129"),
            ):
                o = OpenWrt(
                    {
                        "interfaces": [
                            {
                                "name": "wg0",
                                "type": "wireguard",
                                "private_key": "sGQitlaWF8LJjmNJOPoQkm9BVAtMtdfwpFT6zLSixlQ=",
                                "port": 51820,
                                "addresses": [
                                    {
                                        "proto": "static",
                                        "family": family,
                                        "address": address,
                                        "mask": invalid_mask,
                                    }
                                ],
                            }
                        ]
                    }
                )
                with self.assertRaises(ValidationError):
                    o.validate()

        with self.subTest("Reject resolved out-of-range WireGuard mask variables"):
            for family, address, resolved_mask in (
                ("ipv4", "10.0.0.3", "7"),
                ("ipv4", "10.0.0.3", "33"),
                ("ipv6", "fd00::1", "3"),
                ("ipv6", "fd00::1", "129"),
            ):
                o = OpenWrt(
                    {
                        "interfaces": [
                            {
                                "name": "wg0",
                                "type": "wireguard",
                                "private_key": "sGQitlaWF8LJjmNJOPoQkm9BVAtMtdfwpFT6zLSixlQ=",
                                "port": 51820,
                                "addresses": [
                                    {
                                        "proto": "static",
                                        "family": family,
                                        "address": address,
                                        "mask": "{{ mask }}",
                                    }
                                ],
                            }
                        ]
                    },
                    context={"mask": resolved_mask},
                )
                with self.assertRaises(ValidationError):
                    o.validate()

        with self.subTest("Reject unresolved WireGuard masks on render"):
            for family, address in (("ipv4", "10.0.0.3"), ("ipv6", "fd00::1")):
                o = OpenWrt(
                    {
                        "interfaces": [
                            {
                                "name": "wg0",
                                "type": "wireguard",
                                "private_key": "sGQitlaWF8LJjmNJOPoQkm9BVAtMtdfwpFT6zLSixlQ=",
                                "port": 51820,
                                "addresses": [
                                    {
                                        "proto": "static",
                                        "family": family,
                                        "address": address,
                                        "mask": "{{ mask }}",
                                    }
                                ],
                            }
                        ]
                    }
                )
                o.validate()
                with self.assertRaises(ValidationError):
                    o.render()

    def test_render_wireguard_peer(self):
        o = OpenWrt(
            {
                "wireguard_peers": [
                    {
                        "interface": "wg0",
                        "public_key": "rn+isMBpyQ4HX6ZzE709bKnZw5IaLZoIS3hIjmfKCkk=",
                        "allowed_ips": ["10.0.0.1/32"],
                        "endpoint_host": "192.168.1.42",
                        "endpoint_port": 40840,
                        "preshared_key": "oPZmGdHBseaV1TF0julyElNuJyeKs2Eo+o62R/09IB4=",
                        "persistent_keepalive": 30,
                        "route_allowed_ips": True,
                    }
                ]
            }
        )
        expected = self._tabs("""package network

config wireguard_wg0 'wgpeer_wg0'
    list allowed_ips '10.0.0.1/32'
    option endpoint_host '192.168.1.42'
    option endpoint_port '40840'
    option persistent_keepalive '30'
    option preshared_key 'oPZmGdHBseaV1TF0julyElNuJyeKs2Eo+o62R/09IB4='
    option public_key 'rn+isMBpyQ4HX6ZzE709bKnZw5IaLZoIS3hIjmfKCkk='
    option route_allowed_ips '1'
""")
        self.assertEqual(o.render(), expected)

    def test_render_wireguard_peer_with_variables(self):
        o = OpenWrt(
            {
                "wireguard_peers": [
                    {
                        "interface": "wg0",
                        "public_key": "{{public_key_8097b09be57a4b278e2ef2ea9ea809f3}}",
                        "allowed_ips": [
                            "{{server_ip_network_8097b09be57a4b278e2ef2ea9ea809f3}}"
                        ],
                        "endpoint_host": "{{vpn_host_8097b09be57a4b278e2ef2ea9ea809f3}}",
                        "endpoint_port": 40840,
                        "preshared_key": "{{pre_key_8097b09be57a4b278e2ef2ea9ea809f3}}",
                        "persistent_keepalive": 30,
                        "route_allowed_ips": True,
                    }
                ]
            },
            context={
                "server_ip_network_8097b09be57a4b278e2ef2ea9ea809f3": "10.0.0.1/32",
                "vpn_host_8097b09be57a4b278e2ef2ea9ea809f3": "192.168.1.42",
                "public_key_8097b09be57a4b278e2ef2ea9ea809f3": "rn+isMBpyQ4HX6ZzE709bKnZw5IaLZoIS3hIjmfKCkk=",
                "pre_key_8097b09be57a4b278e2ef2ea9ea809f3": "oPZmGdHBseaV1TF0julyElNuJyeKs2Eo+o62R/09IB4=",
            },
        )
        expected = self._tabs("""package network

config wireguard_wg0 'wgpeer_wg0'
    list allowed_ips '10.0.0.1/32'
    option endpoint_host '192.168.1.42'
    option endpoint_port '40840'
    option persistent_keepalive '30'
    option preshared_key 'oPZmGdHBseaV1TF0julyElNuJyeKs2Eo+o62R/09IB4='
    option public_key 'rn+isMBpyQ4HX6ZzE709bKnZw5IaLZoIS3hIjmfKCkk='
    option route_allowed_ips '1'
""")
        self.assertEqual(o.render(), expected)

    def test_render_wireguard_peer_no_endpoint_host(self):
        o = OpenWrt(
            {
                "wireguard_peers": [
                    {
                        "interface": "wg0",
                        "public_key": "rn+isMBpyQ4HX6ZzE709bKnZw5IaLZoIS3hIjmfKCkk=",
                        "allowed_ips": ["10.0.0.1/32"],
                        "endpoint_port": 40840,
                        "preshared_key": "oPZmGdHBseaV1TF0julyElNuJyeKs2Eo+o62R/09IB4=",
                        "persistent_keepalive": 30,
                        "route_allowed_ips": True,
                    }
                ]
            }
        )
        expected = self._tabs("""package network

config wireguard_wg0 'wgpeer_wg0'
    list allowed_ips '10.0.0.1/32'
    option persistent_keepalive '30'
    option preshared_key 'oPZmGdHBseaV1TF0julyElNuJyeKs2Eo+o62R/09IB4='
    option public_key 'rn+isMBpyQ4HX6ZzE709bKnZw5IaLZoIS3hIjmfKCkk='
    option route_allowed_ips '1'
""")
        self.assertEqual(o.render(), expected)

    def test_parse_wireguard_peer(self):
        native = self._tabs("""package network

config wireguard_wg0 'wgpeer_wg0'
    list allowed_ips '10.0.0.1/32'
    option endpoint_host '192.168.1.42'
    option endpoint_port '40840'
    option persistent_keepalive '30'
    option preshared_key 'oPZmGdHBseaV1TF0julyElNuJyeKs2Eo+o62R/09IB4='
    option public_key 'rn+isMBpyQ4HX6ZzE709bKnZw5IaLZoIS3hIjmfKCkk='
    option route_allowed_ips '1'
""")
        expected = {
            "wireguard_peers": [
                {
                    "allowed_ips": ["10.0.0.1/32"],
                    "endpoint_host": "192.168.1.42",
                    "endpoint_port": 40840,
                    "interface": "wg0",
                    "persistent_keepalive": 30,
                    "preshared_key": "oPZmGdHBseaV1TF0julyElNuJyeKs2Eo+o62R/09IB4=",
                    "public_key": "rn+isMBpyQ4HX6ZzE709bKnZw5IaLZoIS3hIjmfKCkk=",
                    "route_allowed_ips": True,
                }
            ]
        }
        o = OpenWrt(native=native)
        self.assertEqual(o.config, expected)

    _multiple_peers_netjson = {
        "wireguard_peers": [
            {
                "interface": "wg0",
                "public_key": "rn+isMBpyQ4HX6ZzE709bKnZw5IaLZoIS3hIjmfKCkk=",
                "allowed_ips": ["10.0.0.1/32"],
                "preshared_key": "oPZmGdHBseaV1TF0julyElNuJyeKs2Eo+o62R/09IB4=",
                "persistent_keepalive": 30,
                "route_allowed_ips": True,
            },
            {
                "interface": "wg0",
                "public_key": "e8yh3kIrMjLVZPi5DS1BU3j3mWkYWrCXvnLSvNkW7HM=",
                "allowed_ips": ["10.0.0.2/32"],
                "preshared_key": "oPZmGdHBseaV1TF0julyElNuJyeKs2Eo+o62R/09IB4=",
                "persistent_keepalive": 30,
                "route_allowed_ips": True,
            },
        ]
    }

    _multiple_peers_uci = """package network

config wireguard_wg0 'wgpeer_wg0'
    list allowed_ips '10.0.0.1/32'
    option persistent_keepalive '30'
    option preshared_key 'oPZmGdHBseaV1TF0julyElNuJyeKs2Eo+o62R/09IB4='
    option public_key 'rn+isMBpyQ4HX6ZzE709bKnZw5IaLZoIS3hIjmfKCkk='
    option route_allowed_ips '1'

config wireguard_wg0 'wgpeer_wg0_2'
    list allowed_ips '10.0.0.2/32'
    option persistent_keepalive '30'
    option preshared_key 'oPZmGdHBseaV1TF0julyElNuJyeKs2Eo+o62R/09IB4='
    option public_key 'e8yh3kIrMjLVZPi5DS1BU3j3mWkYWrCXvnLSvNkW7HM='
    option route_allowed_ips '1'
"""

    def test_render_multiple_wireguard_peers(self):
        o = OpenWrt(self._multiple_peers_netjson)
        expected = self._tabs(self._multiple_peers_uci)
        self.assertEqual(o.render(), expected)

    def test_parse_multiple_wireguard_peers(self):
        o = OpenWrt(native=self._multiple_peers_uci)
        self.assertEqual(o.config, self._multiple_peers_netjson)

    def test_render_dash(self):
        o = OpenWrt(
            {
                "wireguard_peers": [
                    {
                        "interface": "wg-dash",
                        "public_key": "rn+isMBpyQ4HX6ZzE709bKnZw5IaLZoIS3hIjmfKCkk=",
                        "allowed_ips": ["10.0.0.1/32"],
                        "endpoint_host": "192.168.1.42",
                        "endpoint_port": 40840,
                        "preshared_key": "oPZmGdHBseaV1TF0julyElNuJyeKs2Eo+o62R/09IB4=",
                        "persistent_keepalive": 30,
                        "route_allowed_ips": True,
                    }
                ]
            }
        )
        expected = self._tabs("""package network

config wireguard_wg_dash 'wgpeer_wg_dash'
    list allowed_ips '10.0.0.1/32'
    option endpoint_host '192.168.1.42'
    option endpoint_port '40840'
    option persistent_keepalive '30'
    option preshared_key 'oPZmGdHBseaV1TF0julyElNuJyeKs2Eo+o62R/09IB4='
    option public_key 'rn+isMBpyQ4HX6ZzE709bKnZw5IaLZoIS3hIjmfKCkk='
    option route_allowed_ips '1'
""")
        self.assertEqual(o.render(), expected)
