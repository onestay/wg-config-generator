from typing import Sequence
from jinja2 import Environment, PackageLoader, select_autoescape
import qrcode

from wg_config_generator.config import (
    WireGuardClientConfig,
    WireGuardConfig,
)
from wg_config_generator.interfaces import (
    Hooks,
    WireGuardKeyPairGenerator,
    WireGuardNextIpGenerator,
    WireguardPskGenerator,
)


class WireGuard:
    def __init__(
        self,
        wg_config: WireGuardConfig,
        keypair_generator: WireGuardKeyPairGenerator,
        psk_generator: WireguardPskGenerator,
        next_ip_generator: WireGuardNextIpGenerator,
        hooks: Sequence[Hooks] | None = None,
    ) -> None:
        self.hooks = hooks or []
        self.j2_env = Environment(
            loader=PackageLoader("wg_config_generator"), autoescape=select_autoescape()
        )
        self.wg_config = wg_config
        self.keypair_generator = keypair_generator
        self.psk_generator = psk_generator
        self.next_ip_generator = next_ip_generator

        # self._init_db()

    def _gen_config(self, config: WireGuardClientConfig, qr_code: bool = False):
        config_template = self.j2_env.get_template(f"{config.template_format}.j2")
        context = {"client": config, "wg": self.wg_config}

        result = config_template.render(context)
        print(result)
        if qr_code:
            qr = qrcode.QRCode()
            qr.add_data(result)
            qr.print_ascii()

    def generate_client(
        self, name: str, config_format: str | None = None, qr_code: bool = True
    ):
        keypair = self.keypair_generator.generate_keypair()
        psk = self.psk_generator.generate_psk()
        next_ip = self.next_ip_generator.get_next()

        if next_ip not in self.wg_config.network:
            raise RuntimeError(
                f"next ip {next_ip} is not in network for config {self.wg_config.network}"
            )
        client_allowed_ips = [self.wg_config.network] + self.wg_config.allowed_ips
        config = WireGuardClientConfig(
            name=name,
            pubkey=keypair.pubkey,
            privkey=keypair.privkey,
            psk=psk,
            address=next_ip,
            allowed_ips=client_allowed_ips,
        )
        if config_format:
            config.template_format = config_format

        self._gen_config(config, qr_code)

        for hook in self.hooks:
            print(f"running hook: {hook.__class__.__name__}")
            hook.after(self.wg_config, config)
