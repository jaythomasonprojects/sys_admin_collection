# install_updates

Installs pending updates on Ubuntu 24.04/26.04, Debian 13 and Windows, once, when you run it. It
has no schedule and no on/off switch, so only call it when you mean to do maintenance.

```yaml
- name: Install updates with permission to reboot
  ansible.builtin.include_role:
    name: install_updates
  vars:
    install_updates_reboot: true
```

The role works on its own. On any other platform it fails before changing anything.

## Linux

The role refreshes the APT lists and runs a safe upgrade of the installed native packages, keeping
holds and sources as they are. A safe upgrade can add new dependencies but holds back any upgrade
that would remove a package, so check for held-back packages after a run. It then updates
system-wide Flatpak deployments and, if enabled, the default user's npm packages, in that order.
It skips Flatpak or npm if the command isn't installed, and npm if the user's prefix has no packages.

To maintain npm packages, set `install_updates_npm_enabled: true` and supply an existing non-root
`default_user`. The role resolves that account before any Linux maintenance, even if npm isn't
installed. npm runs as that account,
with its resolved `HOME` and `NPM_CONFIG_PREFIX` set to `~/.local`, matching `install_app`.
It updates all npm packages in that user's prefix, not only the current inventory selection.
Existing system-wide npm packages are left untouched.

It doesn't install package managers, add remotes, update user Flatpaks or project packages, or upgrade
to a new operating-system release. Flatpak respects its masks. npm updates within what `npm update`
allows, which isn't always the latest major version. A version pinned at install time isn't a hold,
so this role can still upgrade it.

## Windows

The role installs only the Critical, Security and Update Rollup categories, because they're the
least disruptive by default. Other categories, such as drivers and feature upgrades, aren't
installed. It then updates the installed Chocolatey packages using the host's configured sources
and package pins. It skips Chocolatey if the executable is absent. A Chocolatey failure fails
the run even if Windows Update succeeded.

The role leaves any Windows Update pause in place, so an empty result while paused doesn't mean the
host is up to date. To install updates on a paused host, enable `unattended_updates` first to remove
its pause. That role's automatic-reboot setting is separate.

## Reboots

`install_updates_reboot: true` allows a reboot when one is needed; it doesn't force one. On Linux,
the role checks `/var/run/reboot-required` once all channels are done. On Windows, the
`win_updates` module handles its own reboot, reconnection and remaining updates. If Chocolatey
reports a required or installer-initiated restart, the role reports it and uses `win_reboot`
only with permission. An installer can restart Windows and interrupt later tasks even without
that permission. The native action can fail if it cannot connect to check the initial boot time.

On Debian, a missing reboot marker doesn't prove the host needs no reboot.

Reverting this repository doesn't undo package updates. Recover with the platform's own rollback.
