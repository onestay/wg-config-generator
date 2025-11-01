from ipaddress import IPv4Address
from typing import Protocol

from wg_config_generator.config import (
    WireGuardClientConfig,
    WireGuardConfig,
    WireGuardKeyPair,
)


class WireGuardKeyPairGenerator(Protocol):
    def generate_keypair(self) -> WireGuardKeyPair: ...


class WireguardPskGenerator(Protocol):
    def generate_psk(self) -> str: ...


class WireGuardNextIpGenerator(Protocol):
    def get_next(self, step: int = 1) -> IPv4Address: ...


class Hooks(Protocol):
    def after(self, wg_config: WireGuardConfig, client: WireGuardClientConfig): ...
