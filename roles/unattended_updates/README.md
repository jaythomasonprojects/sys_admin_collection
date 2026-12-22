# unattended_updates

Sets lasting automatic-update policy on Linux (Ubuntu 24.04/26.04 and Debian 13) and Windows.
Applying policy doesn't install updates or reboot the host; use `install_updates` for that.

```yaml
- name: Disable unattended installation without permitting automatic reboots
  ansible.builtin.include_role:
    name: unattended_updates
  vars:
    unattended_updates_enabled: false
```

The role works on its own. On any other platform it fails before changing anything.

`unattended_updates_enabled: false` doesn't skip the role. It applies a disabled policy.

## Linux

The role installs `unattended-upgrades` and owns `/etc/apt/apt.conf.d/20auto-upgrades` and
`/etc/apt/apt.conf.d/52sys-admin-auto-updates`.

- Enabled: on systemd, the APT timers are unmasked, enabled and running.
- Disabled: the three periodic counters are set to zero. Installed tools, shared timers and other
  APT policy stay as they are, and an upgrade already running isn't cancelled.

The role clears package-provided origin allow-lists before setting its own patterns. An empty origin
list selects only the Ubuntu or Debian security pocket. Security updates needing dependencies
outside that pocket can be held back. APT files that load later can still override these patterns,
and scheduling without systemd is left to the package.

Reboot permission and timing apply to Ubuntu and Debian alike.

## Windows

### Pausing updates

Disabling sets a rolling seven-day pause (UTC) straight away. A scheduled task running as Local
Service renews it at boot, on registration and daily.

While paused, affected updates are hidden from `install_updates` too, so an empty scan doesn't mean
the host is up to date. The role doesn't lift the pause around installation.

### Suppressing automatic reboots

With automatic reboots disallowed, a separate Local Service task moves active hours at boot, on
registration and every four hours, so the current time always falls inside active hours. The role
also sets the Windows Update policy values `AUOptions` to 4 and `NoAutoRebootWithLoggedOnUsers` to 1.
Microsoft [documents this pair together](https://learn.microsoft.com/en-us/windows/deployment/update/waas-restart):
option 4 selects automatic download and scheduled installation, on which the logged-on-user
restart policy depends. Microsoft discourages that legacy policy and documents Windows 11
limitations, so it isn't a reliable no-reboot guarantee. These controls make automatic
reboots unlikely but can't rule them out: deadlines, other policy and missed renewals can still
force one. You can still reboot on purpose, and Windows Update services stay available.

### Reversing

Re-enabling updates removes the pause task and its six UTC timestamps. Allowing automatic reboots
removes the active-hours task, and removes `AUOptions` and `NoAutoRebootWithLoggedOnUsers` whoever
set them. It removes the active-hours values only when its task or reboot suppression was still in
place, so preferences a user set on an unmanaged host stay. Each task is stopped before its registry
values are removed. Unrelated values and shared keys stay, and scripts no longer needed are deleted.

When reboots are allowed and none of the role's suppression is left, repeat runs leave Windows'
normal preferences alone. Scheduled renewals can move the timestamps forward without Ansible
reporting a policy change.

Reversing hands preference management back to Windows; it doesn't restore an earlier snapshot.

Suppression outlives the role. A host stays paused until this role runs on it with
`unattended_updates_enabled: true`, and keeps reboot suppression until it runs with
`unattended_updates_win_auto_reboot: true`. Dropping the role from a play, or deleting it, leaves
the scheduled tasks running.

### Licence

The Windows actions are adapted from the MIT-licensed
[unattend generator](https://github.com/cschneegans/unattend-generator/tree/c112aa81e5d35fe06b5c57f7fa09aeb112a9d456).
The scripts keep their attribution and the [upstream licence](files/LICENSE.unattend-generator.txt).
