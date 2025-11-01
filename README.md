# wg-config-generator

A tool for generating WireGuard client configurations with automatic IP management and optional Ansible integration.

## Features

- **Automatic client configuration generation** - Creates WireGuard peer configs with minimal input
- **QR code support** - Print QR codes for easy mobile device setup
- **IP address management** - Automatically increments IP addresses for new clients
- **Post-generation hooks** - Extensible hook system for custom actions
- **Ansible integration** - Built-in hook to update Ansible variable files (optionally encrypted with ansible-vault)

## Installation

No pip package is currently available. The easiest way to run the program is using [uv](https://github.com/astral-sh/uv):

```bash
# Clone the repository
git clone https://github.com/onestay/wg-config-generator
cd wg-config-generator

# Run directly with uv
uv run -m wg_config_generator.main <client_name>
```

## Configuration

By default, `wg-config-generator` looks for its configuration file at:
```
$HOME/.config/wg-config-generator/config.json
```

Use the `-c` option to specify a different location:
```bash
uv run -m wg_config_generator.main -c /path/to/config.json <client_name>
```

### Basic Configuration

Create a `config.json` file with the following structure:

```json
{
  "wg_config": {
    "network": "10.0.0.0/24",
    "prefixLength": 24,
    "serverAddr": "10.0.0.1",
    "server_interface_name": "wg0",
    "pubkey": "<server_public_key>",
    "endpoint": "<your.wireguard.endpoint>",
    "listenPort": 51820,
    "dns": ["192.168.1.1", "192.168.1.2"],
    "allowedIps": ["0.0.0.0/0"]
  }
}
```

**Configuration options:**

- `network` - The WireGuard network CIDR (e.g., `10.0.0.0/24`)
- `prefixLength` - Network prefix length
- `serverAddr` - Server IP address within the WireGuard network
- `server_interface_name` - Name of the WireGuard interface on the server
- `pubkey` - Server's WireGuard public key
- `endpoint` - Public endpoint address for clients to connect to (e.g., `vpn.example.com:51820`)
- `listenPort` - Port the server listens on
- `dns` - DNS servers to configure on clients
- `allowedIps` - IP ranges that should be routed through the VPN (use `["0.0.0.0/0"]` for all traffic)

## Usage

Generate a new client configuration:

```bash
uv run -m wg_config_generator.main <client_name>
```

This will:
1. Generate a new client configuration with an auto-assigned IP address
2. Display a QR code for easy mobile setup (if applicable)
3. Execute any configured post-generation hooks

## Ansible Integration

The Ansible hook automatically updates a variable file with new client configurations, making it easy to manage WireGuard peers through Ansible playbooks.

### Setup

1. Extend your `config.json`:

```json
{
  "wg_config": {
    ...
  },
  "ansible_config_file": "/path/to/your/ansible/vars/wg_client_generator_extra_hosts.yaml",
  "ansible_encrypted": true
}
```

2. Create the initial variable file:

```bash
echo -n '{}' > /path/to/your/ansible/vars/wg_client_generator_extra_hosts.yaml
```

### Generated Format

The hook generates a variable file in this format:

```json
{
  "wg0_extra_clients": [
    {
      "name": "my_client_name",
      "wireguard_ip": "10.0.0.2",
      "wireguard_pubkey": "<client_public_key>",
      "psk": "<pre_shared_key>",
      "allowed_ips": ["10.0.0.2/32"]
    }
  ]
}
```

You can then use these variables in your Ansible playbooks to configure the WireGuard server.

### Encryption with ansible-vault

Since the generated file contains pre-shared keys, it's recommended to encrypt it.

**Configuration:**
- Set `"ansible_encrypted": true` in your config file
- Ensure your `ansible.cfg` is configured so that `ansible-vault encrypt` and `ansible-vault decrypt` work without additional arguments

The tool will automatically:
- Decrypt the file before updating it
- Re-encrypt it after writing changes

**Example ansible.cfg:**
```ini
[defaults]
vault_password_file = ~/.ansible/vault_pass.txt
```

## License

MIT

## Contributing

Feel free to open merge requests.
