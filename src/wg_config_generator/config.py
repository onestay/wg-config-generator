from pathlib import Path
from pydantic import BaseModel, ConfigDict, Field, FilePath, IPvAnyAddress
from pydantic.alias_generators import to_camel
import ipaddress


class WireGuardConfig(BaseModel):
    prefix_length: int
    dns: list[ipaddress.IPv4Address]
    server_addr: ipaddress.IPv4Address
    network: ipaddress.IPv4Network
    pubkey: str
    endpoint: IPvAnyAddress
    listen_port: int = Field(gt=0, le=65535)
    allowed_ips: list[ipaddress.IPv4Network]
    server_interface_name: str

    model_config = ConfigDict(
        alias_generator=to_camel, populate_by_name=True, from_attributes=True
    )


class WireGuardKeyPair(BaseModel):
    pubkey: str
    privkey: str


class WireGuardClientConfig(WireGuardKeyPair):
    name: str
    psk: str
    address: ipaddress.IPv4Address
    template_format: str = "wg_config"
    allowed_ips: list[ipaddress.IPv4Network]


config_home = Path.home() / ".config/wg-config-generator"


class WgConfigGeneratorConfig(BaseModel):
    wg_config: WireGuardConfig
    next_ip_cache_path: Path = Field(default=config_home / "ip-cache")
    ansible_config_file: FilePath | None
    ansible_encrypted: bool = False
