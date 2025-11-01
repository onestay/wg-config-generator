from ipaddress import IPv4Address, IPv4Network
import json
from pydantic import BaseModel, RootModel
from pathlib import Path

from wg_config_generator.config import WireGuardClientConfig, WireGuardConfig
import subprocess
import tempfile
from collections.abc import MutableMapping


class Entry(BaseModel):
    name: str
    wireguard_ip: IPv4Address
    wireguard_pubkey: str
    psk: str
    allowed_ips: list[IPv4Network]


class Entries(RootModel, MutableMapping):
    root: dict[str, list[Entry]]

    def __getitem__(self, item) -> list[Entry]:
        return self.root[item]

    def __delitem__(self, key) -> None:
        self.root[key].pop()

    def __len__(self) -> int:
        return len(self.root)

    def __setitem__(self, key, value) -> None:
        self.root[key] = value


class AnsibleHook:
    def __init__(self, filename: Path, encrypted: bool = False) -> None:
        self.filename = filename
        self.encrypted = encrypted
        self.key_format = "{interface_name}_extra_clients"

        if not filename.exists():
            raise RuntimeError(f"{filename} does not exist. Please create it first")
        if not filename.is_file():
            raise RuntimeError(f"{filename} is not a regular file")
        try:
            self.read_file()
        except json.JSONDecodeError as err:
            raise RuntimeError(f"{filename} is not valid JSON: {err}") from err

    def find_ansible_root_dir(self) -> Path:
        for parent in self.filename.parents:
            if (parent / "ansible.cfg").exists():
                return parent

        raise RuntimeError(f"ansible.cfg not found in any parent of {self.filename}")

    def read_file(self) -> Entries:
        if not self.encrypted:
            content = self.filename.read_text()
        else:
            ansible_root_dir = self.find_ansible_root_dir()
            out = subprocess.run(
                ["ansible-vault", "decrypt", "--output", "-", self.filename],
                cwd=ansible_root_dir,
                stdout=subprocess.PIPE,
                check=True,
                text=True,
            )

            content = out.stdout

        return Entries.model_validate_json(content)

    def write_file(self, entries: Entries):
        if not self.encrypted:
            self.filename.write_text(entries.model_dump_json(indent=2))
            return

        with tempfile.NamedTemporaryFile(mode="w+t") as fd:
            fd.write(entries.model_dump_json(indent=2))
            fd.flush()
            subprocess.run(
                ["ansible-vault", "encrypt", "--output", str(self.filename), fd.name],
                cwd=self.find_ansible_root_dir(),
                check=True,
            )

    def after(self, wg_config: WireGuardConfig, client: WireGuardClientConfig):
        entries = self.read_file()

        new_entry = Entry(
            name=client.name,
            wireguard_ip=client.address,
            wireguard_pubkey=client.pubkey,
            psk=client.psk,
            allowed_ips=[IPv4Network((client.address, 32))],
        )
        entries_key = entries.setdefault(
            self.key_format.format(interface_name=wg_config.server_interface_name), []
        )

        for entry in entries_key:
            if entry.name == new_entry.name:
                raise RuntimeError(f"duplicate name {entry.name}")

        entries_key.append(new_entry)

        self.write_file(entries)
