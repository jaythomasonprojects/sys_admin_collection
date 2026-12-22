# time_sync

Points the system time client at one upstream server: chrony on Linux (Ubuntu 24.04/26.04 and Debian
13), Windows Time on Windows.

```yaml
- name: Configure the native time client
  ansible.builtin.include_role:
    name: time_sync
  vars:
    time_sync_server: time.example.invalid
```

## Before you run it

The role needs root or sudo on Linux, or administrative access on Windows. Unsupported platforms
fail before anything changes, even when `time_sync_enabled` is false.

On Ubuntu 26.04, the packaged systemd conditions skip chrony in ordinary containers. Test the
service on a VM or bare-metal host rather than overriding the condition.

## Linux

The role installs chrony and keeps the service enabled and running.

In `/etc/chrony/chrony.conf` it keeps one `server <upstream> iburst` line and comments out any other
`server`, `pool` and `peer` lines. It also comments out the standard `/etc/chrony/sources.d` and
`/run/chrony-dhcp` source imports, leaving their files in place, so package, installer and DHCP
sources there don't run alongside your upstream.

If `/etc/chrony/conf.d/sys-admin-ntp.conf` exists, the role removes only
`authselectmode ignore` and leaves the rest. That setting makes chrony treat authenticated (NTS) and
plain NTP sources alike. Once the role has switched off the authenticated sources, chrony selects
the plain upstream without it, so keeping it would only weaken source selection.
Other chrony settings and custom fragments are yours to manage. Review any unexpected sources from
custom fragments before rolling out.

### Startup restoration

When `time_sync_restore_time` is true, the role adds a standalone `-s` to `DAEMON_OPTS` in
`/etc/default/chrony`, keeping the other options. Either way, it adds a `driftfile` line if none
exists. At startup, chrony can then step the clock from the RTC or a later drift-file timestamp.
That's an approximate startup time: it doesn't account for time spent powered off and doesn't prove
network synchronisation.

`time_sync_restore_time: false` removes the standalone `-s`. It keeps drift data and normal
synchronisation, and leaves packaged service units, security options and container conditions alone.

The role edits the last `DAEMON_OPTS=` line without running the file as shell. It fails, leaving
the file unchanged, if that line's value is empty or isn't one quoted or unquoted word followed by
at most a comment (for example `DAEMON_OPTS=-F 1`). Quote literal options and run again. Values
containing `$` or backticks are refused, even when quoted or escaped, rather than changing shell
expansion into literal text.

## Windows

The role sets local W32Time `Parameters\NtpServer` to the upstream with client flag `,0x8`,
`Parameters\Type=NTP` and `TimeProviders\NtpClient\Enabled=1`, and keeps W32Time automatic and
running. Domain members deliberately use this source rather than the domain hierarchy. Group Policy
can override these local settings. This configures a client only, not an NTP server or domain
controller.

## Changes and checks

Changed configuration restarts the time service; unchanged runs don't. A configured service or
registry doesn't prove the host is synchronising with the upstream.

`time_sync_enabled: false` skips the role. It doesn't undo earlier configuration or startup options.
