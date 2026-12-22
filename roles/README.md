# Role catalogue

Choose individual roles for your playbooks. Each role's README covers its
prerequisites, inputs and behaviour.

| Role | Outcome | Platforms |
| --- | --- | --- |
| [allow_ping](allow_ping/README.md) | Allow ping through the Windows firewall. | Windows |
| [install_app](install_app/README.md) | Install applications. | Ubuntu 24.04/26.04, Debian 13, Windows |
| [install_updates](install_updates/README.md) | Install pending updates when requested. | Ubuntu 24.04/26.04, Debian 13, Windows |
| [network_config](network_config/README.md) | Manage DHCP DNS acceptance and selected network configuration. | Ubuntu 24.04/26.04, Debian 13 |
| [ssh](ssh/README.md) | Configure OpenSSH and keys for existing accounts. | Ubuntu 24.04/26.04, Debian 13, Windows |
| [time_sync](time_sync/README.md) | Configure the system time client. | Ubuntu 24.04/26.04, Debian 13, Windows |
| [unattended_updates](unattended_updates/README.md) | Set automatic-update policy. | Ubuntu 24.04/26.04, Debian 13, Windows |

Windows Firewall commonly blocks inbound ping unless a rule allows it. By default,
`allow_ping` removes its two allow rules; other rules can still allow ping.
