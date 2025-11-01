from ipaddress import IPv4Network, IPv4Address
from wg_config_generator.config import WireGuardKeyPair

import subprocess
import shutil
from pathlib import Path


class WireGuardCliGenerator:
    def __init__(self, wg_cli_path: str | None = None) -> None:
        self.wg_cli_path = wg_cli_path or shutil.which("wg")
        if not self.wg_cli_path:
            raise RuntimeError('"wg" utility not found in path.')

    def generate_keypair(self) -> WireGuardKeyPair:
        cmd = [self.wg_cli_path, "genkey"]

        out = subprocess.run(cmd, stdout=subprocess.PIPE, text=True, check=True)
        privkey = out.stdout.rstrip("\n")

        cmd = [self.wg_cli_path, "pubkey"]
        out_pubkey = subprocess.run(
            cmd, stdout=subprocess.PIPE, input=privkey, text=True, check=True
        )
        pubkey = out_pubkey.stdout.rstrip("\n")

        return WireGuardKeyPair(pubkey=pubkey, privkey=privkey)

    def generate_psk(self) -> str:
        cmd = [self.wg_cli_path, "genpsk"]

        out = subprocess.run(cmd, stdout=subprocess.PIPE, text=True, check=True)

        return out.stdout.rstrip("\n")


class WireGuardNextIpGeneratorFile:
    def __init__(
        self, network: IPv4Network, file: Path, start: int | None = None
    ) -> None:
        self.start = start or 10
        self.file = file
        if self.file.exists():
            with self.file.open("r") as fd:
                self.current = int(fd.read())
        else:
            self.current = None
        self.network = network

    def get_next(self, step: int = 1) -> IPv4Address:
        if self.current:
            next = self.current + step
        else:
            next = self.start

        next_ip = self.network[next]

        self.file.write_text(str(next))

        return next_ip
