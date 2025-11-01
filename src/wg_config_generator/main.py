from pathlib import Path
from wg_config_generator.config import (
    WgConfigGeneratorConfig,
)
from wg_config_generator.hooks.ansible import AnsibleHook
from wg_config_generator.impl.wg import (
    WireGuardCliGenerator,
    WireGuardNextIpGeneratorFile,
)
from wg_config_generator.wg import WireGuard
import argparse


def parse_args():
    config_default = Path.home() / ".config/wg-config-generator/config.json"
    parser = argparse.ArgumentParser(prog="wg-config-generator")
    parser.add_argument("client_name")
    parser.add_argument("-c", "--config", default=str(config_default))

    return parser.parse_args()


def main(client_name: str, config: WgConfigGeneratorConfig):
    wg_config = config.wg_config

    cli_generator = WireGuardCliGenerator()
    next_ip_file_generator = WireGuardNextIpGeneratorFile(
        wg_config.network, Path(config.next_ip_cache_path)
    )
    hooks = []
    if config.ansible_config_file:
        hooks.append(
            AnsibleHook(
                filename=config.ansible_config_file, encrypted=config.ansible_encrypted
            )
        )

    wireguard = WireGuard(
        wg_config,
        psk_generator=cli_generator,
        keypair_generator=cli_generator,
        next_ip_generator=next_ip_file_generator,
        hooks=hooks,
    )

    wireguard.generate_client(client_name)


if __name__ == "__main__":
    args = parse_args()
    with open(args.config) as fd:
        config = WgConfigGeneratorConfig.model_validate_json(fd.read())

    main(args.client_name, config)
