# ssh

Configures an installed OpenSSH on Linux (Ubuntu 24.04/26.04 and Debian 13) and Windows: client and
server policy, keys for existing accounts, service state and the Windows firewall rule.

```yaml
- name: Maintain existing-account SSH access
  ansible.builtin.include_role:
    name: ssh
  vars:
    ssh_authorized_keys:
      - name: operator
        keys:
          - "{{ operator_public_key }}"
```

On any other platform the role fails before changing anything, even when `ssh_enabled` is false.
`ssh_enabled: false` otherwise skips the role. It doesn't undo policy, keys, firewall or service
state.

## Before you run it

Install and set up OpenSSH, its host keys and working management access first. Linux needs root or
sudo. Windows needs administrative access to key files, the built-in SFTP server and PowerShell as
the SSH shell. Accounts must already exist; key maintenance needs no account password.

The role doesn't bootstrap access, generate host keys or recover a host you can't reach. Linux
firewall policy is handled elsewhere.

After changing the listener port, reconnect on the new port. On Windows, the firewall rule opens
both the previous and new ports until the detached activation narrows it to the new one. If
activation is interrupted, both ports stay open until the role next runs successfully.

The server defaults allow password sign-in and X11 forwarding, like the stock Ubuntu and Debian
configuration. Set `ssh_server_password_authentication: 'no'` where hosts should take keys only.

## Keys

An account with no `keys` entry is left alone. On Linux the role only adds keys, so an empty
per-account list removes nothing. On Windows it replaces each declared list, and an explicitly empty
list clears that account's keys. An empty top-level `ssh_authorized_keys` leaves all keys alone.

On a Proxmox node, leave `ssh_authorized_keys` empty: root's key file there is a link that the
cluster manages.

On Windows, the role looks up every account before preparing any profile, and prepares every profile
before writing keys, so a misspelt account fails before anything changes. Paths come from each
account's SID and profile, not guesses from the account name. Each account's `.ssh` directory and
key file are limited to the account, Administrators and SYSTEM, because Win32-OpenSSH refuses key
files with wider permissions.

The Windows server configuration has no `Match Group administrators` block, so administrators sign
in with the keys in their own profile like everyone else.
`C:\ProgramData\ssh\administrators_authorized_keys` is left in place but grants no access.

## Files the role owns

On Linux the role owns `/etc/ssh/ssh_config.d/00-sys-admin-ssh.conf` and
`/etc/ssh/sshd_config.d/00-sys-admin-sshd.conf`, not the main files or other drop-ins. The packaged
main files must include the drop-in directories.

An existing `/etc/ssh/sshd_config.d/99-sys-admin-sshd.conf` is not removed. Review it and
retire it manually when migrating, after confirming the managed policy preserves access. Settings
not supplied by the managed drop-in can still take effect from the old file.

The server policy loads before cloud-init's because OpenSSH uses the first value it reads for
authentication settings. Client host overrides come before the general `Host *` defaults, in the
order you list them.

On Windows the role owns the whole of `C:\ProgramData\ssh\sshd_config`, including the SFTP
subsystem, and the `OpenSSH Server (sshd)` TCP firewall rule. It doesn't manage Windows client
policy.

## Validation

On Linux, the role validates the complete server configuration before deploying, after deploying and
again before restarting. If the new policy is rejected, the role restores the managed file's
previous contents, owner and mode, or removes it if this was the first write. Unchanged policy
doesn't restart the service. The client drop-in is checked on its own, not together with the main
`ssh_config`.

Windows validates a candidate file before putting it in place. The service restarts when the
configuration or firewall rule changes, and also when the rule allows any port besides the
listener's, which finishes an interrupted activation.

These checks don't make key changes all-or-nothing, and they don't prove that every user or `Match`
context can still log in. The role can't repair a lost or overwritten main `sshd_config`; restore
that separately, through console access.

## Check mode

Check mode doesn't prove that the new configuration activates or that access still works. On Windows
it reads account identities and firewall ports to preview the changes that depend on them, but it
doesn't validate, activate or test a replacement server configuration.
