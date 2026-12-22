# network_config

```yaml
- role: network_config
  vars:
    network_config_dns_enabled: true
```

Maintains DHCP DNS acceptance, selected complete Netplan files and NetworkManager
daemon drop-ins on Ubuntu 24.04/26.04 and Debian 13. The role checks the platform
even when no configuration is selected. Unsupported platforms fail before any changes.
On supported hosts, disabling DNS management and selecting no files leaves networking alone.
See [defaults](defaults/main.yml) and [argument specifications](meta/argument_specs.yml)
for inputs.

## DNS servers and search domains from DHCP

Accepts DHCP-provided DNS servers/search domains while retaining manual values.
It does not enable DHCP, create profiles, replace the resolver or install a manager.

Saved NetworkManager Ethernet/Wi-Fi profiles are covered, including inactive
profiles without activation. Networkd uses existing definitions associated with
known Ethernet/Wi-Fi links, without carrier/lease requirements. VPN, cellular and
virtual networking are excluded. No matching profiles means no DNS changes.

Changed NetworkManager profiles use native reapply on active devices. Networkd
uses readable DNS-only drop-ins and change-driven reload. Neither invokes Netplan.
The networkd drop-in is named `90-sys-admin-dns.conf`. An existing
`90-ansible-dns.conf` is left in place: review and retire it manually when migrating,
as its settings can still affect the same network definition.

## Ownership and secrets

Complete native profile inputs must preserve identities, addressing and bindings.
Only named files and DNS acceptance properties are edited; omitting a file does
not delete it. Netplan is installed only for selected complete files. Selected
daemon drop-ins require NetworkManager before either kind of file is written.
Keep private profiles in Vault. Complete files/backups are root-only, and private
profile output/diffs are suppressed.

## Activation and recovery

Changed complete Netplan files generate before application; daemon drop-ins reload
configuration separately. Unchanged runs and check mode do not activate networking.

**Warning:** application can interrupt SSH or activate other pending settings.
Netplan evaluates its full saved set; DNS reapply/reload is not isolated either.
Keep console recovery, then verify fresh SSH and DNS. There is no automatic rollback.
If generation fails, rejected YAML remains on disk: restore selected backups before
another apply or reboot.
