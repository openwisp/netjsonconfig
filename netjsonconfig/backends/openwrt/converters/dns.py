from .base import OpenWrtConverter
from .interfaces import Interfaces


class Dns(OpenWrtConverter):
    """
    Adds the DNS settings to a dedicated interface
    if the other converters did not generate any interface,
    the backward conversion is performed by ``Interfaces``
    """

    @classmethod
    def should_run_forward(cls, config):
        return any(config.get(key) for key in Interfaces._dns_keys.values())

    def to_intermediate(self):
        network = self.intermediate_data.get("network", [])
        if any(block[".type"] == "interface" for block in network):
            return
        interface = Interfaces._dns_interface.copy()
        # UCI does not support multiple blocks with the same name
        while any(block[".name"] == interface[".name"] for block in network):
            interface[".name"] += "_"
        if not self.dsa:
            interface["ifname"] = interface.pop("device")
        for uci_key, netjson_key in Interfaces._dns_keys.items():
            if self.netjson.get(netjson_key):
                interface[uci_key] = " ".join(self.netjson[netjson_key])
        return {"network": [self.sorted_dict(interface)]}
