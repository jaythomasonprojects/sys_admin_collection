# allow_ping

Lets a Windows host answer IPv4 and IPv6 ping, through two inbound firewall rules it owns:
`Allow ICMPv4 ping` and `Allow ICMPv6 ping`.

```yaml
- role: allow_ping
  vars:
    allow_ping_enabled: true
```

The default is `false`, and with it the role removes both rules on every run. Turning ping on by
hand through those rules won't stick.

Removing the rules doesn't stop ping if another firewall rule allows it, such as Windows' own
"File and Printer Sharing (Echo Request)" rules.

The role checks for Windows before changing either rule, even when ping is disabled.
On any other platform it fails without making changes.
