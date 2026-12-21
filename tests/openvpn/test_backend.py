import copy
import tarfile
import unittest

from netjsonconfig import OpenVpn
from netjsonconfig.exceptions import ValidationError


class TestBackend(unittest.TestCase):
    """
    tests for OpenVpn backend
    """

    maxDiff = None

    def test_server_protocol_address_families(self):
        def check_protocol(protocol):
            backend = OpenVpn(
                {
                    "openvpn": [
                        {
                            "name": "test-server",
                            "mode": "server",
                            "dev": "tun0",
                            "proto": protocol,
                        }
                    ]
                }
            )
            rendered = backend.render()
            self.assertIn(f"\nproto {protocol}\n", rendered)
            parsed = OpenVpn(native=rendered)
            self.assertEqual(parsed.config["openvpn"][0]["proto"], protocol)

        with self.subTest(protocol="udp4"):
            check_protocol("udp4")

        with self.subTest(protocol="udp6"):
            check_protocol("udp6")

        with self.subTest(protocol="tcp4-server"):
            check_protocol("tcp4-server")

        with self.subTest(protocol="tcp6-server"):
            check_protocol("tcp6-server")

    def test_auto_client_protocol_address_families(self):
        def check_protocol(server_protocol, client_protocol):
            config = OpenVpn.auto_client(
                host="vpn.test.com",
                server={
                    "name": "test-client",
                    "mode": "server",
                    "dev": "tun0",
                    "proto": server_protocol,
                },
            )
            self.assertEqual(config["openvpn"][0]["proto"], client_protocol)
            self.assertIn(f"\nproto {client_protocol}\n", OpenVpn(config).render())

        with self.subTest(protocol="udp4"):
            check_protocol(server_protocol="udp4", client_protocol="udp4")

        with self.subTest(protocol="udp6"):
            check_protocol(server_protocol="udp6", client_protocol="udp6")

        with self.subTest(protocol="tcp4-server"):
            check_protocol(server_protocol="tcp4-server", client_protocol="tcp4-client")

        with self.subTest(protocol="tcp6-server"):
            check_protocol(server_protocol="tcp6-server", client_protocol="tcp6-client")

    def test_server_mode(self):
        c = OpenVpn(
            {
                "openvpn": [
                    {
                        "auth": "SHA1",
                        "auth_user_pass_verify": "",
                        "auth_nocache": True,
                        "ca": "ca.pem",
                        "cert": "cert.pem",
                        "cipher": "BF-CBC",
                        "client_cert_not_required": False,
                        "client_to_client": False,
                        "comp_lzo": "yes",
                        "crl_verify": "crl.pem",
                        "dev": "tap0",
                        "dev_type": "tap",
                        "dh": "dh.pem",
                        "down": "",
                        "duplicate_cn": True,
                        "engine": "rsax",
                        "fast_io": True,
                        "fragment": 0,
                        "group": "nogroup",
                        "keepalive": "20 60",
                        "key": "key.pem",
                        "local": "",
                        "log": "/var/log/openvpn.log",
                        "mode": "server",
                        "name": "test-server",
                        "mssfix": 1450,
                        "mtu_disc": "no",
                        "mtu_test": False,
                        "mute": 0,
                        "mute_replay_warnings": True,
                        "ns_cert_type": "",
                        "persist_key": True,
                        "persist_tun": True,
                        "port": 1194,
                        "proto": "udp",
                        "script_security": 0,
                        "secret": "",
                        "status": "/var/log/openvpn.status 10",
                        "status_version": 1,
                        "tls_server": True,
                        "tls_auth": "tls_auth.key 0",
                        "tun_ipv6": False,
                        "up": "",
                        "up_delay": 0,
                        "user": "nobody",
                        "username_as_common_name": False,
                        "verb": 3,
                    }
                ]
            }
        )
        expected = """# openvpn config: test-server

auth SHA1
auth-nocache
ca ca.pem
cert cert.pem
cipher BF-CBC
comp-lzo yes
crl-verify crl.pem
dev tap0
dev-type tap
dh dh.pem
duplicate-cn
engine rsax
fast-io
group nogroup
keepalive 20 60
key key.pem
log /var/log/openvpn.log
mode server
mssfix 1450
mtu-disc no
mute-replay-warnings
persist-key
persist-tun
port 1194
proto udp
script-security 0
status /var/log/openvpn.status 10
status-version 1
tls-auth tls_auth.key 0
tls-server
user nobody
verb 3
"""
        self.assertEqual(c.render(), expected)

    def test_server_mode_with_data_ciphers(self):
        c = OpenVpn(
            {
                "openvpn": [
                    {
                        "auth": "SHA1",
                        "auth_user_pass_verify": "",
                        "auth_nocache": True,
                        "ca": "ca.pem",
                        "cert": "cert.pem",
                        "data_ciphers": [
                            {"cipher": "AES-256-GCM", "optional": False},
                            {"cipher": "AES-128-GCM", "optional": False},
                            {"cipher": "CHACHA20-POLY1305", "optional": True},
                        ],
                        "data_ciphers_fallback": "AES-128-GCM",
                        "cipher": "AES-128-GCM",
                        "client_cert_not_required": False,
                        "client_to_client": False,
                        "comp_lzo": "adaptive",
                        "crl_verify": "crl.pem",
                        "dev": "tap0",
                        "dev_type": "tap",
                        "dh": "dh.pem",
                        "down": "",
                        "duplicate_cn": True,
                        "engine": "rsax",
                        "fast_io": True,
                        "fragment": 0,
                        "group": "nogroup",
                        "keepalive": "20 60",
                        "key": "key.pem",
                        "local": "",
                        "log": "/var/log/openvpn.log",
                        "mode": "server",
                        "name": "test-server",
                        "mssfix": 1450,
                        "mtu_disc": "no",
                        "mtu_test": False,
                        "mute": 0,
                        "mute_replay_warnings": True,
                        "ns_cert_type": "",
                        "persist_key": True,
                        "persist_tun": True,
                        "port": 1194,
                        "proto": "udp",
                        "script_security": 0,
                        "secret": "",
                        "status": "/var/log/openvpn.status 10",
                        "status_version": 1,
                        "tls_server": True,
                        "tls_auth": "tls_auth.key 0",
                        "tun_ipv6": False,
                        "up": "",
                        "up_delay": 0,
                        "user": "nobody",
                        "username_as_common_name": False,
                        "verb": 3,
                    }
                ]
            }
        )
        expected = """# openvpn config: test-server

auth SHA1
auth-nocache
ca ca.pem
cert cert.pem
cipher AES-128-GCM
comp-lzo adaptive
crl-verify crl.pem
data-ciphers AES-256-GCM:AES-128-GCM:?CHACHA20-POLY1305
data-ciphers-fallback AES-128-GCM
dev tap0
dev-type tap
dh dh.pem
duplicate-cn
engine rsax
fast-io
group nogroup
keepalive 20 60
key key.pem
log /var/log/openvpn.log
mode server
mssfix 1450
mtu-disc no
mute-replay-warnings
persist-key
persist-tun
port 1194
proto udp
script-security 0
status /var/log/openvpn.status 10
status-version 1
tls-auth tls_auth.key 0
tls-server
user nobody
verb 3
"""
        self.assertEqual(c.render(), expected)

    def test_client_mode(self):
        c = OpenVpn(
            {
                "openvpn": [
                    {
                        "auth": "SHA256",
                        "auth_user_pass": "",
                        "auth_nocache": True,
                        "ca": "ca.pem",
                        "cert": "cert.pem",
                        "cipher": "AES-128-CBC",
                        "comp_lzo": "adaptive",
                        "dev": "tun0",
                        "dev_type": "tun",
                        "down": "/home/user/down-command.sh",
                        "engine": "",
                        "fast_io": False,
                        "fragment": 0,
                        "group": "",
                        "keepalive": "",
                        "key": "key.pem",
                        "local": "",
                        "log": "/var/log/openvpn.log",
                        "mode": "p2p",
                        "mssfix": 1450,
                        "mtu_disc": "yes",
                        "mtu_test": True,
                        "mute": 10,
                        "mute_replay_warnings": True,
                        "name": "test-client",
                        "nobind": True,
                        "ns_cert_type": "server",
                        "persist_key": True,
                        "persist_tun": True,
                        "port": 1195,
                        "proto": "tcp-client",
                        "pull": True,
                        "remote": [
                            {"host": "vpn1.test.com", "port": 1194},
                            {"host": "176.9.43.231", "port": 1195, "proto": "udp4"},
                            {"host": "176.9.43.232", "port": 1195, "proto": "auto"},
                            {"host": "176.9.43.233", "port": 1196, "proto": "udp6"},
                        ],
                        "resolv_retry": "infinite",
                        "script_security": 1,
                        "secret": "",
                        "status": "/var/log/openvpn.status 30",
                        "status_version": 1,
                        "tls_client": True,
                        "tls_auth": "tls_auth.key 1",
                        "tls_cipher": (
                            "TLS-DHE-RSA-WITH-AES-256-CBC-SHA:"
                            "TLS-ECDHE-RSA-WITH-AES-256-CBC-SHA:"
                            "@SECLEVEL=0"
                        ),
                        "topology": "p2p",
                        "tun_ipv6": True,
                        "up": "/home/user/up-command.sh",
                        "up_delay": 10,
                        "user": "nobody",
                        "verb": 1,
                    }
                ]
            }
        )
        expected = """# openvpn config: test-client

auth SHA256
auth-nocache
ca ca.pem
cert cert.pem
cipher AES-128-CBC
comp-lzo adaptive
dev tun0
dev-type tun
down /home/user/down-command.sh
key key.pem
log /var/log/openvpn.log
mode p2p
mssfix 1450
mtu-disc yes
mtu-test
mute 10
mute-replay-warnings
nobind
ns-cert-type server
persist-key
persist-tun
port 1195
proto tcp-client
pull
remote vpn1.test.com 1194
remote 176.9.43.231 1195 udp4
remote 176.9.43.232 1195
remote 176.9.43.233 1196 udp6
resolv-retry infinite
script-security 1
status /var/log/openvpn.status 30
status-version 1
tls-auth tls_auth.key 1
tls-cipher TLS-DHE-RSA-WITH-AES-256-CBC-SHA:TLS-ECDHE-RSA-WITH-AES-256-CBC-SHA:@SECLEVEL=0
tls-client
topology p2p
tun-ipv6
up /home/user/up-command.sh
up-delay 10
user nobody
verb 1
"""
        self.assertEqual(c.render(), expected)

    def test_client_mode_data_cihpers(self):
        c = OpenVpn(
            {
                "openvpn": [
                    {
                        "auth": "SHA256",
                        "auth_user_pass": "",
                        "auth_nocache": True,
                        "ca": "ca.pem",
                        "cert": "cert.pem",
                        "cipher": "AES-128-GCM",
                        "data_ciphers": [
                            {"cipher": "AES-256-GCM", "optional": False},
                            {"cipher": "AES-128-GCM", "optional": False},
                            {"cipher": "CHACHA20-POLY1305", "optional": True},
                        ],
                        "data_ciphers_fallback": "AES-128-GCM",
                        "comp_lzo": "adaptive",
                        "dev": "tun0",
                        "dev_type": "tun",
                        "down": "/home/user/down-command.sh",
                        "engine": "",
                        "fast_io": False,
                        "fragment": 0,
                        "group": "",
                        "keepalive": "",
                        "key": "key.pem",
                        "local": "",
                        "log": "/var/log/openvpn.log",
                        "mode": "p2p",
                        "mssfix": 1450,
                        "mtu_disc": "yes",
                        "mtu_test": True,
                        "mute": 10,
                        "mute_replay_warnings": True,
                        "name": "test-client",
                        "nobind": True,
                        "ns_cert_type": "server",
                        "persist_key": True,
                        "persist_tun": True,
                        "port": 1195,
                        "proto": "tcp-client",
                        "pull": True,
                        "remote": [
                            {"host": "vpn1.test.com", "port": 1194},
                            {"host": "176.9.43.231", "port": 1195, "proto": "udp4"},
                            {"host": "176.9.43.232", "port": 1195, "proto": "auto"},
                            {"host": "176.9.43.233", "port": 1196, "proto": "udp6"},
                        ],
                        "resolv_retry": "infinite",
                        "script_security": 1,
                        "secret": "",
                        "status": "/var/log/openvpn.status 30",
                        "status_version": 1,
                        "tls_client": True,
                        "tls_auth": "tls_auth.key 1",
                        "topology": "p2p",
                        "tun_ipv6": True,
                        "up": "/home/user/up-command.sh",
                        "up_delay": 10,
                        "user": "nobody",
                        "verb": 1,
                    }
                ]
            }
        )
        expected = """# openvpn config: test-client

auth SHA256
auth-nocache
ca ca.pem
cert cert.pem
cipher AES-128-GCM
comp-lzo adaptive
data-ciphers AES-256-GCM:AES-128-GCM:?CHACHA20-POLY1305
data-ciphers-fallback AES-128-GCM
dev tun0
dev-type tun
down /home/user/down-command.sh
key key.pem
log /var/log/openvpn.log
mode p2p
mssfix 1450
mtu-disc yes
mtu-test
mute 10
mute-replay-warnings
nobind
ns-cert-type server
persist-key
persist-tun
port 1195
proto tcp-client
pull
remote vpn1.test.com 1194
remote 176.9.43.231 1195 udp4
remote 176.9.43.232 1195
remote 176.9.43.233 1196 udp6
resolv-retry infinite
script-security 1
status /var/log/openvpn.status 30
status-version 1
tls-auth tls_auth.key 1
tls-client
topology p2p
tun-ipv6
up /home/user/up-command.sh
up-delay 10
user nobody
verb 1
"""
        self.assertEqual(c.render(), expected)

    _simple_conf = {
        "openvpn": [
            {
                "name": "test",
                "ca": "ca.pem",
                "cert": "cert.pem",
                "dev": "tap0",
                "dev_type": "tap",
                "dh": "dh.pem",
                "key": "key.pem",
                "mode": "server",
                "proto": "udp",
                "status": "",
                "status_version": 1,
                "tls_server": True,
            }
        ]
    }

    def test_no_status_file(self):
        c = OpenVpn(self._simple_conf)
        output = c.render()
        self.assertNotIn("status", output)
        self.assertNotIn("status-version", output)

    def test_status_file_no_seconds(self):
        conf = copy.deepcopy(self._simple_conf)
        conf["openvpn"][0]["status"] = "/var/run/openvpn.status"
        c = OpenVpn(conf)
        self.assertIn("status /var/run/openvpn.status", c.render())

    def test_server_bridge(self):
        c = OpenVpn(
            {
                "openvpn": [
                    {
                        "ca": "ca.pem",
                        "cert": "cert.pem",
                        "dev": "tap0",
                        "dev_type": "tap",
                        "dh": "dh.pem",
                        "key": "key.pem",
                        "mode": "server",
                        "name": "bridged",
                        "proto": "udp",
                        "server_bridge": "10.8.0.4 255.255.255.0 10.8.0.128 10.8.0.254",
                        "tls_server": True,
                    }
                ]
            }
        )
        expected = """# openvpn config: bridged

ca ca.pem
cert cert.pem
dev tap0
dev-type tap
dh dh.pem
key key.pem
mode server
proto udp
server-bridge 10.8.0.4 255.255.255.0 10.8.0.128 10.8.0.254
tls-server
"""
        self.assertEqual(c.render(), expected)

    def test_server_bridge_proxy(self):
        c = OpenVpn(
            {
                "openvpn": [
                    {
                        "ca": "ca.pem",
                        "cert": "cert.pem",
                        "dev": "tap0",
                        "dev_type": "tap",
                        "dh": "dh.pem",
                        "key": "key.pem",
                        "mode": "server",
                        "name": "bridged-proxy",
                        "proto": "udp",
                        "server_bridge": "",
                        "tls_server": True,
                    }
                ]
            }
        )
        expected = """# openvpn config: bridged-proxy

ca ca.pem
cert cert.pem
dev tap0
dev-type tap
dh dh.pem
key key.pem
mode server
proto udp
server-bridge
tls-server
"""
        self.assertEqual(c.render(), expected)

    def test_server_routed(self):
        c = OpenVpn(
            {
                "openvpn": [
                    {
                        "ca": "ca.pem",
                        "cert": "cert.pem",
                        "dev": "tap0",
                        "dev_type": "tap",
                        "dh": "dh.pem",
                        "key": "key.pem",
                        "mode": "server",
                        "name": "routed",
                        "proto": "udp",
                        "server": "10.8.0.0 255.255.0.0",
                        "tls_server": True,
                    }
                ]
            }
        )
        expected = """# openvpn config: routed

ca ca.pem
cert cert.pem
dev tap0
dev-type tap
dh dh.pem
key key.pem
mode server
proto udp
server 10.8.0.0 255.255.0.0
tls-server
"""
        self.assertEqual(c.render(), expected)

    def test_additional_properties(self):
        c = OpenVpn(
            {
                "openvpn": [
                    {
                        "ca": "ca.pem",
                        "cert": "cert.pem",
                        "dev": "tap0",
                        "dev_type": "tap",
                        "dh": "dh.pem",
                        "key": "key.pem",
                        "mode": "server",
                        "name": "test-properties",
                        "proto": "udp",
                        "tls_server": True,
                        "z_falsy": False,
                        "z_list": ["test1", "test2"],
                        "z_number": 5,
                        "z_string": "string",
                        "z_true_val": True,
                    }
                ]
            }
        )
        expected = """# openvpn config: test-properties

ca ca.pem
cert cert.pem
dev tap0
dev-type tap
dh dh.pem
key key.pem
mode server
proto udp
tls-server
z-list test1
z-list test2
z-number 5
z-string string
z-true-val
"""
        self.assertEqual(c.render(), expected)

    def test_double(self):
        o = OpenVpn(
            {
                "openvpn": [
                    {
                        "ca": "ca.pem",
                        "cert": "cert.pem",
                        "dev": "tap0",
                        "dev_type": "tap",
                        "dh": "dh.pem",
                        "key": "key.pem",
                        "mode": "server",
                        "name": "test-1",
                        "proto": "udp",
                        "tls_server": True,
                    },
                    {
                        "ca": "ca.pem",
                        "cert": "cert.pem",
                        "dev": "tap0",
                        "dev_type": "tap",
                        "dh": "dh.pem",
                        "key": "key.pem",
                        "mode": "server",
                        "name": "test-2",
                        "port": 1195,
                        "proto": "udp",
                        "tls_server": True,
                    },
                ]
            }
        )
        expected = """# openvpn config: test-1

ca ca.pem
cert cert.pem
dev tap0
dev-type tap
dh dh.pem
key key.pem
mode server
proto udp
tls-server

# openvpn config: test-2

ca ca.pem
cert cert.pem
dev tap0
dev-type tap
dh dh.pem
key key.pem
mode server
port 1195
proto udp
tls-server
"""
        self.assertEqual(o.render(), expected)

    def test_generate(self):
        o = OpenVpn(
            {
                "openvpn": [
                    {
                        "ca": "ca.pem",
                        "cert": "cert.pem",
                        "dev": "tap0",
                        "dev_type": "tap",
                        "dh": "dh.pem",
                        "key": "key.pem",
                        "mode": "server",
                        "name": "test-1",
                        "proto": "udp",
                        "tls_server": True,
                    },
                    {
                        "ca": "ca.pem",
                        "cert": "cert.pem",
                        "dev": "tap0",
                        "dev_type": "tap",
                        "dh": "dh.pem",
                        "key": "key.pem",
                        "mode": "server",
                        "name": "test-2",
                        "port": 1195,
                        "proto": "udp",
                        "tls_server": True,
                    },
                ]
            }
        )
        tar = tarfile.open(fileobj=o.generate(), mode="r")
        self.assertEqual(len(tar.getmembers()), 2)
        # network
        vpn1 = tar.getmember("test-1.conf")
        contents = tar.extractfile(vpn1).read().decode()
        expected = """ca ca.pem
cert cert.pem
dev tap0
dev-type tap
dh dh.pem
key key.pem
mode server
proto udp
tls-server
"""
        self.assertEqual(contents, expected)
        # vpn 2
        vpn2 = tar.getmember("test-2.conf")
        contents = tar.extractfile(vpn2).read().decode()
        expected = """ca ca.pem
cert cert.pem
dev tap0
dev-type tap
dh dh.pem
key key.pem
mode server
port 1195
proto udp
tls-server
"""
        self.assertEqual(contents, expected)

    def test_auto_client_simple(self):
        client_config = OpenVpn.auto_client(
            "vpn1.test.com",
            {
                "ca": "ca.pem",
                "cert": "cert.pem",
                "dev": "tap0",
                "dev_type": "tap",
                "dh": "dh.pem",
                "key": "key.pem",
                "mode": "server",
                "name": "example-vpn",
                "proto": "udp",
            },
        )
        o = OpenVpn(client_config)
        expected = """# openvpn config: example-vpn

ca ca.pem
cert cert.pem
dev tap0
dev-type tap
key key.pem
mode p2p
nobind
proto udp
remote vpn1.test.com 1195
resolv-retry infinite
"""
        self.assertEqual(o.render(), expected)

    def test_auto_client_tls(self):
        client_config = OpenVpn.auto_client(
            "vpn2.test.com",
            {
                "ca": "ca.pem",
                "cert": "cert.pem",
                "dev": "tap0",
                "dev_type": "tap",
                "dh": "dh.pem",
                "key": "key.pem",
                "mode": "server",
                "name": "example-vpn",
                "port": 1196,
                "proto": "tcp-server",
                "server_bridge": "10.8.0.4 255.255.255.0 10.8.0.128 10.8.0.254",
                "tls_server": True,
            },
        )
        o = OpenVpn(client_config)
        expected = """# openvpn config: example-vpn

ca ca.pem
cert cert.pem
dev tap0
dev-type tap
key key.pem
mode p2p
nobind
proto tcp-client
pull
remote vpn2.test.com 1196
resolv-retry infinite
tls-client
"""
        self.assertEqual(o.render(), expected)

    def test_auto_client_complex(self):
        config = {
            "dev": "tap0",
            "dev_type": "tap",
            "dh": "dh.pem",
            "mode": "server",
            "name": "example-vpn",
            "proto": "tcp-server",
            "tls_server": True,
            "comp_lzo": "yes",
            "auth": "RSA-SHA1",
            "cipher": "AES-128-CFB",
            "engine": "dynamic",
            "ns_cert_type": "client",
            "server_bridge": "",
            "script_security": 1,
            "log": "/var/log/openvpn/tap0.log",
        }
        client_config = OpenVpn.auto_client(
            "vpn1.test.com",
            config,
            ca_path="{{ca_path_1}}",
            ca_contents="{{ca_contents_1}}",
            cert_path="{{cert_path_1}}",
            cert_contents="{{cert_contents_1}}",
            key_path="{{key_path_1}}",
            key_contents="{{key_contents_1}}",
        )
        o = OpenVpn(client_config)
        expected = """# openvpn config: example-vpn

auth RSA-SHA1
ca {{ca_path_1}}
cert {{cert_path_1}}
cipher AES-128-CFB
comp-lzo yes
dev tap0
dev-type tap
key {{key_path_1}}
log /var/log/tap0.log
mode p2p
nobind
ns-cert-type server
proto tcp-client
pull
remote vpn1.test.com 1195
resolv-retry infinite
script-security 2
tls-client

# ---------- files ---------- #

# path: {{ca_path_1}}
# mode: 0600

{{ca_contents_1}}

# path: {{cert_path_1}}
# mode: 0600

{{cert_contents_1}}

# path: {{key_path_1}}
# mode: 0600

{{key_contents_1}}

"""
        self.assertEqual(o.render(), expected)

    def test_auto_client_ns_cert_type_empty(self):
        client_config = OpenVpn.auto_client(
            "vpn1.test.com",
            {
                "ca": "ca.pem",
                "cert": "cert.pem",
                "dev": "tap0",
                "dev_type": "tap",
                "dh": "dh.pem",
                "key": "key.pem",
                "mode": "server",
                "name": "example-vpn",
                "proto": "udp",
                "server": "10.8.0.0 255.255.0.0",
                "tls_server": True,
                "ns_cert_type": "",
            },
        )
        o = OpenVpn(client_config)
        expected = """# openvpn config: example-vpn

ca ca.pem
cert cert.pem
dev tap0
dev-type tap
key key.pem
mode p2p
nobind
proto udp
pull
remote vpn1.test.com 1195
resolv-retry infinite
tls-client
"""
        self.assertEqual(o.render(), expected)

    def test_auto_client_compress_allow_compression(self):
        client_config = OpenVpn.auto_client(
            "vpn1.test.com",
            {
                "ca": "ca.pem",
                "cert": "cert.pem",
                "dev": "tap0",
                "dev_type": "tap",
                "dh": "dh.pem",
                "key": "key.pem",
                "mode": "server",
                "name": "example-vpn",
                "proto": "udp",
                "server": "10.8.0.0 255.255.0.0",
                "tls_server": True,
                "compress": "lz4-v2",
                "allow_compression": "asym",
            },
        )
        o = OpenVpn(client_config)
        expected = """# openvpn config: example-vpn

allow-compression asym
ca ca.pem
cert cert.pem
compress lz4-v2
dev tap0
dev-type tap
key key.pem
mode p2p
nobind
proto udp
pull
remote vpn1.test.com 1195
resolv-retry infinite
tls-client
"""
        self.assertEqual(o.render(), expected)

    def _get_client(self):
        return OpenVpn.auto_client(
            "vpn1.test.com",
            {
                "ca": "ca.pem",
                "cert": "cert.pem",
                "dev": "tap0",
                "dev_type": "tap",
                "dh": "dh.pem",
                "key": "key.pem",
                "mode": "server",
                "name": "example-vpn",
                "proto": "udp",
            },
        )

    def test_resolv_retry_number(self):
        client = self._get_client()
        client["openvpn"][0]["resolv_retry"] = "10"
        o = OpenVpn(client)
        self.assertIn("resolv-retry 10", o.render())

    def test_resolv_retry_disabled(self):
        client = self._get_client()
        client["openvpn"][0]["resolv_retry"] = "0"
        o = OpenVpn(client)
        self.assertIn("resolv-retry 0", o.render())

    def test_resolv_retry_infinite(self):
        client = self._get_client()
        client["openvpn"][0]["resolv_retry"] = "infinite"
        o = OpenVpn(client)
        self.assertIn("resolv-retry infinite", o.render())

    def test_resolv_retry_not_present(self):
        client = self._get_client()
        del client["openvpn"][0]["resolv_retry"]
        o = OpenVpn(client)
        self.assertNotIn("resolv-retry", o.render())

    def test_resolv_retry_invalid(self):
        client = self._get_client()
        client["openvpn"][0]["resolv_retry"] = "true"
        o = OpenVpn(client)
        with self.assertRaises(ValidationError):
            o.validate()

    def test_double_rendering(self):
        o = OpenVpn(self._simple_conf)
        self.assertEqual(o.render(), o.render())

    def test_override(self):
        template = {
            "openvpn": [
                {
                    "name": "test",
                    "ca": "TEST",
                    "cert": "TEST",
                    "dev": "TEST",
                    "dev_type": "TEST",
                    "dh": "TEST",
                    "key": "TEST",
                }
            ]
        }
        o = OpenVpn(self._simple_conf, templates=[template])
        # ensure dummy values in template have been overridden
        self.assertDictEqual(o.config, self._simple_conf)

    _openvpn_server_tls_auth_config = {
        "openvpn": [
            {
                "name": "test",
                "ca": "/etc/openvpn/ca.pem",
                "cert": "/etc/openvpn/cert.pem",
                "dev": "tap0",
                "dev_type": "tap",
                "dh": "/etc/openvpn/dh.pem",
                "key": "/etc/openvpn/key.pem",
                "mode": "server",
                "proto": "udp",
                "status": "",
                "status_version": 1,
                "tls_server": True,
                "tls_auth": (
                    "#\n"
                    "# 2048 bit OpenVPN static key\n"
                    "#\n-----BEGIN OpenVPN Static key V1-----\n"
                    "tls-auth-key\n"
                    "-----END OpenVPN Static key V1-----"
                ),
            },
            {
                "name": "test2",
                "ca": "/etc/openvpn/ca2.pem",
                "cert": "/etc/openvpn/cert2.pem",
                "dev": "tap1",
                "dev_type": "tap",
                "dh": "/etc/openvpn/dh2.pem",
                "key": "/etc/openvpn/key2.pem",
                "mode": "server",
                "proto": "udp",
                "status": "",
                "status_version": 1,
                "tls_server": True,
                "tls_auth": (
                    "#\n"
                    "# 2048 bit OpenVPN static key\n"
                    "#\n-----BEGIN OpenVPN Static key V1-----\n"
                    "tls-auth-key2\n"
                    "-----END OpenVPN Static key V1-----"
                ),
            },
        ],
    }

    _openvpn_server_tls_auth_render = """# openvpn config: test

ca /etc/openvpn/ca.pem
cert /etc/openvpn/cert.pem
dev tap0
dev-type tap
dh /etc/openvpn/dh.pem
key /etc/openvpn/key.pem
mode server
proto udp
tls-auth /etc/openvpn/tap0_tls_auth.key 0
tls-server

# openvpn config: test2

ca /etc/openvpn/ca2.pem
cert /etc/openvpn/cert2.pem
dev tap1
dev-type tap
dh /etc/openvpn/dh2.pem
key /etc/openvpn/key2.pem
mode server
proto udp
tls-auth /etc/openvpn/tap1_tls_auth.key 0
tls-server

# ---------- files ---------- #

# path: /etc/openvpn/tap0_tls_auth.key
# mode: 0600

#
# 2048 bit OpenVPN static key
#
-----BEGIN OpenVPN Static key V1-----
tls-auth-key
-----END OpenVPN Static key V1-----

# path: /etc/openvpn/tap1_tls_auth.key
# mode: 0600

#
# 2048 bit OpenVPN static key
#
-----BEGIN OpenVPN Static key V1-----
tls-auth-key2
-----END OpenVPN Static key V1-----

"""

    _openvpn_client_tls_auth_render = """# openvpn config: test

ca /etc/openvpn/ca.pem
cert /etc/openvpn/cert.pem
dev tap0
dev-type tap
key /etc/openvpn/key.pem
mode p2p
nobind
proto udp
remote vpn1.test.com 1195
resolv-retry infinite
tls-auth /etc/openvpn/tap0_tls_auth.key 1
tls-client

# ---------- files ---------- #

# path: /etc/openvpn/tap0_tls_auth.key
# mode: 0600

#
# 2048 bit OpenVPN static key
#
-----BEGIN OpenVPN Static key V1-----
tls-auth-key
-----END OpenVPN Static key V1-----

"""

    def test_tls_auth_key_present(self):
        server = OpenVpn(self._openvpn_server_tls_auth_config)
        self.assertEqual(server.render(), self._openvpn_server_tls_auth_render)
        client_config = OpenVpn.auto_client(
            "vpn1.test.com",
            self._openvpn_server_tls_auth_config["openvpn"][0],
        )
        client = OpenVpn(client_config)
        self.assertEqual(client.render(), self._openvpn_client_tls_auth_render)

    _openvpn_server_tls_crypt_config = {
        "openvpn": [
            {
                "name": "test",
                "ca": "/etc/openvpn/ca.pem",
                "cert": "/etc/openvpn/cert.pem",
                "dev": "tap0",
                "dev_type": "tap",
                "dh": "/etc/openvpn/dh.pem",
                "key": "/etc/openvpn/key.pem",
                "mode": "server",
                "proto": "udp",
                "tls_server": True,
                "tls_crypt": (
                    "#\n"
                    "# 2048 bit OpenVPN static key\n"
                    "#\n-----BEGIN OpenVPN Static key V1-----\n"
                    "tls-crypt-key\n"
                    "-----END OpenVPN Static key V1-----"
                ),
            }
        ],
    }

    _openvpn_server_tls_crypt_render = """# openvpn config: test

ca /etc/openvpn/ca.pem
cert /etc/openvpn/cert.pem
dev tap0
dev-type tap
dh /etc/openvpn/dh.pem
key /etc/openvpn/key.pem
mode server
proto udp
tls-crypt /etc/openvpn/tap0_tls_crypt.key
tls-server

# ---------- files ---------- #

# path: /etc/openvpn/tap0_tls_crypt.key
# mode: 0600

#
# 2048 bit OpenVPN static key
#
-----BEGIN OpenVPN Static key V1-----
tls-crypt-key
-----END OpenVPN Static key V1-----

"""

    _openvpn_client_tls_crypt_render = """# openvpn config: test

ca /etc/openvpn/ca.pem
cert /etc/openvpn/cert.pem
dev tap0
dev-type tap
key /etc/openvpn/key.pem
mode p2p
nobind
proto udp
remote vpn1.test.com 1195
resolv-retry infinite
tls-client
tls-crypt /etc/openvpn/tap0_tls_crypt.key

# ---------- files ---------- #

# path: /etc/openvpn/tap0_tls_crypt.key
# mode: 0600

#
# 2048 bit OpenVPN static key
#
-----BEGIN OpenVPN Static key V1-----
tls-crypt-key
-----END OpenVPN Static key V1-----

"""

    def test_tls_crypt_schema(self):
        properties = OpenVpn.schema["definitions"]["tunnel"]["properties"]
        self.assertIn("tls_crypt", properties)

    def test_tls_crypt_key_present(self):
        server = OpenVpn(self._openvpn_server_tls_crypt_config)
        self.assertEqual(server.render(), self._openvpn_server_tls_crypt_render)

    def test_tls_crypt_path_present(self):
        config = copy.deepcopy(self._openvpn_server_tls_crypt_config)
        config["openvpn"][0]["tls_crypt"] = "/etc/openvpn/tls_crypt.key"
        output = OpenVpn(config).render()
        self.assertIn("tls-crypt /etc/openvpn/tls_crypt.key\n", output)
        self.assertNotIn("# ---------- files ---------- #", output)

    def test_auto_client_tls_crypt(self):
        client_config = OpenVpn.auto_client(
            "vpn1.test.com", self._openvpn_server_tls_crypt_config["openvpn"][0]
        )
        client = OpenVpn(client_config)
        self.assertEqual(client.render(), self._openvpn_client_tls_crypt_render)

    def test_tls_crypt_quoted_path_with_spaces(self):
        config = copy.deepcopy(self._openvpn_server_tls_crypt_config)
        path = '"/etc/openvpn/tls crypt.key"'
        config["openvpn"][0]["tls_crypt"] = path
        output = OpenVpn(config).render()
        self.assertIn(f"tls-crypt {path}\n", output)
        self.assertNotIn("# ---------- files ---------- #", output)
        client = OpenVpn.auto_client("vpn1.test.com", config["openvpn"][0])
        self.assertNotIn("tls_crypt", client["openvpn"][0])

    def test_auto_client_tls_crypt_path_not_copied(self):
        server = copy.deepcopy(self._openvpn_server_tls_crypt_config["openvpn"][0])
        server["tls_crypt"] = "/etc/openvpn/tls_crypt.key"
        client = OpenVpn.auto_client("vpn1.test.com", server)
        self.assertNotIn("tls_crypt", client["openvpn"][0])

    def test_auto_client_tls_crypt_context_variable(self):
        server = copy.deepcopy(self._openvpn_server_tls_crypt_config["openvpn"][0])
        key = server["tls_crypt"]
        for variable in ["{{tls_crypt_key}}", "{{ tls_crypt_key }}"]:
            with self.subTest(variable=variable):
                server["tls_crypt"] = variable
                client = OpenVpn.auto_client("vpn1.test.com", server)
                self.assertEqual(client["openvpn"][0]["tls_crypt"], variable)
                rendered = OpenVpn(client, context={"tls_crypt_key": key}).render()
                self.assertIn("tls-crypt /etc/openvpn/tap0_tls_crypt.key\n", rendered)
                self.assertIn(key, rendered)

    def test_tls_crypt_unresolved_context_variable(self):
        config = copy.deepcopy(self._openvpn_server_tls_crypt_config)
        config["openvpn"][0]["tls_crypt"] = "{{ tls_crypt_key }}"
        output = OpenVpn(config).render()
        self.assertNotIn("# ---------- files ---------- #", output)

    def test_tls_auth_and_tls_crypt_mutually_exclusive(self):
        config = copy.deepcopy(self._openvpn_server_tls_crypt_config)
        config["openvpn"][0]["tls_auth"] = "/etc/openvpn/tls_auth.key 0"
        with self.assertRaises(ValidationError) as context:
            OpenVpn(config).validate()
        self.assertIn(
            "tls_auth and tls_crypt are mutually exclusive", str(context.exception)
        )
        # an empty value does not count as a conflict
        config["openvpn"][0]["tls_auth"] = ""
        OpenVpn(config).validate()

    def test_ca_same_file_path_for_same_device(self):
        conf = {
            "ca": "/etc/x509/ca.pem",
            "cert": "cert.pem",
            "dev": "tap0",
            "dev_type": "tap",
            "dh": "dh.pem",
            "key": "key.pem",
            "mode": "server",
            "name": "test-1",
            "proto": "udp",
            "tls_server": True,
        }
        ca_file = {"path": "/etc/x509/ca.pem", "mode": "0644", "contents": "testing!"}
        template1 = {
            "openvpn": [{**conf}],
            "files": [ca_file],
        }
        template2 = {
            "openvpn": [
                {
                    **conf,
                    "name": "test-2",
                    "cert": "cert2.pem",
                }
            ],
            "files": [ca_file],
        }
        client = OpenVpn(
            {
                "openvpn": [conf],
            },
            templates=[template1, template2],
        )
        try:
            client.render()
        except ValidationError:
            self.fail("ValidationError raised!")

    def test_compression_options(self):
        """Test modern compress option with various algorithms"""
        c = OpenVpn(
            {
                "openvpn": [
                    {
                        "ca": "ca.pem",
                        "cert": "cert.pem",
                        "cipher": "AES-128-CBC",
                        "compress": "lz4-v2",
                        "dev": "tun0",
                        "dev_type": "tun",
                        "key": "key.pem",
                        "mode": "p2p",
                        "name": "test-compress",
                        "nobind": True,
                        "proto": "udp",
                        "remote": [{"host": "vpn.example.com", "port": 1194}],
                        "resolv_retry": "infinite",
                        "tls_client": True,
                    }
                ]
            }
        )
        expected = """# openvpn config: test-compress

ca ca.pem
cert cert.pem
cipher AES-128-CBC
compress lz4-v2
dev tun0
dev-type tun
key key.pem
mode p2p
nobind
proto udp
remote vpn.example.com 1194
resolv-retry infinite
tls-client
"""
        self.assertEqual(c.render(), expected)

    def test_allow_compression(self):
        """Test allow-compression option"""
        c = OpenVpn(
            {
                "openvpn": [
                    {
                        "ca": "ca.pem",
                        "cert": "cert.pem",
                        "dev": "tap0",
                        "dev_type": "tap",
                        "dh": "dh.pem",
                        "key": "key.pem",
                        "mode": "server",
                        "name": "test-server",
                        "proto": "udp",
                        "tls_server": True,
                        "allow_compression": "no",
                    }
                ]
            }
        )
        expected = """# openvpn config: test-server

allow-compression no
ca ca.pem
cert cert.pem
dev tap0
dev-type tap
dh dh.pem
key key.pem
mode server
proto udp
tls-server
"""
        self.assertEqual(c.render(), expected)

    def test_compress_with_deprecated_comp_lzo(self):
        """Test that both old and new compression options can coexist"""
        c = OpenVpn(
            {
                "openvpn": [
                    {
                        "ca": "ca.pem",
                        "cert": "cert.pem",
                        "comp_lzo": "adaptive",
                        "compress": "stub-v2",
                        "dev": "tun0",
                        "dev_type": "tun",
                        "key": "key.pem",
                        "mode": "p2p",
                        "name": "test-migration",
                        "proto": "udp",
                        "remote": [{"host": "vpn.example.com", "port": 1194}],
                        "tls_client": True,
                    }
                ]
            }
        )
        output = c.render()
        self.assertIn("comp-lzo adaptive", output)
        self.assertIn("compress stub-v2", output)

    def test_compress_algorithms(self):
        """Test all supported compress algorithms"""
        algorithms = ["lzo", "lz4", "lz4-v2", "stub", "stub-v2", "migrate"]
        for algo in algorithms:
            with self.subTest(algo=algo):
                config = OpenVpn(
                    {
                        "openvpn": [
                            {
                                "ca": "ca.pem",
                                "cert": "cert.pem",
                                "compress": algo,
                                "dev": "tun0",
                                "dev_type": "tun",
                                "key": "key.pem",
                                "mode": "p2p",
                                "name": f"test-{algo}",
                                "proto": "udp",
                                "remote": [{"host": "vpn.example.com", "port": 1194}],
                                "tls_client": True,
                            }
                        ]
                    }
                )
                output = config.render()
                self.assertIn(f"compress {algo}", output)

    def test_compress_stub(self):
        """Test compress with stub for compression framing without compression"""
        c = OpenVpn(
            {
                "openvpn": [
                    {
                        "ca": "ca.pem",
                        "cert": "cert.pem",
                        "compress": "stub",
                        "dev": "tun0",
                        "dev_type": "tun",
                        "key": "key.pem",
                        "mode": "p2p",
                        "name": "test-stub-compress",
                        "nobind": True,
                        "proto": "udp",
                        "remote": [{"host": "vpn.example.com", "port": 1194}],
                        "tls_client": True,
                    }
                ]
            }
        )
        expected = """# openvpn config: test-stub-compress

ca ca.pem
cert cert.pem
compress stub
dev tun0
dev-type tun
key key.pem
mode p2p
nobind
proto udp
remote vpn.example.com 1194
tls-client
"""
        self.assertEqual(c.render(), expected)

    def test_allow_compression_asym(self):
        """Test allow-compression option with asym value"""
        c = OpenVpn(
            {
                "openvpn": [
                    {
                        "ca": "ca.pem",
                        "cert": "cert.pem",
                        "dev": "tap0",
                        "dev_type": "tap",
                        "dh": "dh.pem",
                        "key": "key.pem",
                        "mode": "server",
                        "name": "test-server",
                        "proto": "udp",
                        "tls_server": True,
                        "allow_compression": "asym",
                    }
                ]
            }
        )
        expected = """# openvpn config: test-server

allow-compression asym
ca ca.pem
cert cert.pem
dev tap0
dev-type tap
dh dh.pem
key key.pem
mode server
proto udp
tls-server
"""
        self.assertEqual(c.render(), expected)

    def test_allow_compression_yes(self):
        """Test allow-compression option with yes value"""
        c = OpenVpn(
            {
                "openvpn": [
                    {
                        "ca": "ca.pem",
                        "cert": "cert.pem",
                        "dev": "tap0",
                        "dev_type": "tap",
                        "dh": "dh.pem",
                        "key": "key.pem",
                        "mode": "server",
                        "name": "test-server",
                        "proto": "udp",
                        "tls_server": True,
                        "allow_compression": "yes",
                    }
                ]
            }
        )
        expected = """# openvpn config: test-server

allow-compression yes
ca ca.pem
cert cert.pem
dev tap0
dev-type tap
dh dh.pem
key key.pem
mode server
proto udp
tls-server
"""
        self.assertEqual(c.render(), expected)

    def test_compress_empty_migration(self):
        """Test compress with empty string for migration from comp-lzo"""
        c = OpenVpn(
            {
                "openvpn": [
                    {
                        "ca": "ca.pem",
                        "cert": "cert.pem",
                        "comp_lzo": "adaptive",
                        "compress": "",
                        "dev": "tun0",
                        "dev_type": "tun",
                        "key": "key.pem",
                        "mode": "p2p",
                        "name": "test-migration",
                        "proto": "udp",
                        "remote": [{"host": "vpn.example.com", "port": 1194}],
                        "tls_client": True,
                    }
                ]
            }
        )
        output = c.render()
        # comp-lzo adaptive is rendered; compress "" is dropped (falsy) by converter
        self.assertIn("comp-lzo adaptive", output)
        self.assertNotRegex(output, r"\bcompress\b")
