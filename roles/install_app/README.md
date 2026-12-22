# install_app

Installs applications on Ubuntu 24.04/26.04, Debian 13 and Windows. You choose the applications in
inventory or the calling play; each platform has its own lists.

```yaml
- name: Install requested Linux tools
  ansible.builtin.include_role:
    name: install_app
  vars:
    default_user: example_user
    install_app_native_packages: [jq]
    install_app_npm_packages: ['is-odd@3.0.1']
```

The role works on its own. On any other platform it fails before changing anything, even when
`install_app_enabled` is false.

The role only installs. Removing an application from a list, or reverting role code, doesn't remove
or roll back what's already installed.

## Package channels

On Linux the role works through these channels in order: signed APT repositories, native packages,
Debian installers, system-wide Flatpak, then user shell scripts and npm. On Windows it installs
Chocolatey packages (installing Chocolatey first if it's missing), then runs the selected PowerShell
scripts.

The role installs `python3-debian` from the existing package lists before adding sources, so you can
fix a broken source without APT trying to refresh it first. Choose packages and suites that suit the
target distribution: the role doesn't translate Ubuntu PPAs or vouch for vendor `.deb` files.

When the npm or Flatpak lists aren't empty, the role installs the distribution's `npm` or `flatpak`
package with the native packages. npm runs as `default_user`, with its home resolved from the
account and `NPM_CONFIG_PREFIX` set to `~/.local`. Packages go under `~/.local/lib/node_modules`
and commands under `~/.local/bin`, which must be on the user's `PATH`. npm accepts scoped names
and version suffixes. Bare names and exact versions report no change once installed; partial
versions and ranges can report a change on every run. The role doesn't choose a Node.js version,
edit shell profiles, migrate system-wide packages or remove existing installations.

Flatpak installs from a remote named `flathub`, which the role configures. With
`install_app_manage_flatpak_remote: false`, a remote with exactly that name must already exist on
the host.

## System and user entry points

The default entry point installs both system and user applications. Selected Linux scripts or
npm packages need an existing non-root `default_user`; system-only selections need no username.

For a fresh machine, call the role's `system` entry point, create the account, then call `user`.
`system` installs no user applications, and `user` installs no system packages. Both take the same
inputs as `main`.

Calling `user` on its own doesn't install the `npm` package: only `system` does. If npm isn't
already on the host, run `system` (or `main`) first with the same npm list.

## Chocolatey checksum exceptions

For an approved exception, add the package ID to `install_app_choco_checksum_exceptions`.
Use the same spelling as in the app selection. The exception list doesn't select apps.

The role installs the regular selection first with normal Chocolatey checksum behaviour.
Chocolatey ignores download checksums for the whole exception batch, including any dependencies
it downloads in that invocation. The exception applies only to installation; it doesn't change
the host-wide checksum setting or apply to updates. Removing an exception restores normal
verification for future installs without reinstalling the app.

## Debian installers

`install_app_deb_packages` can mix HTTP(S) URLs, absolute paths to files already on the managed
host, and mappings with `source` and an optional `checksum`:

```yaml
install_app_deb_packages:
  - https://vendor.example/tool_1.0_amd64.deb
  - /opt/installers/existing.deb
  - source: https://vendor.example/pinned_1.0_amd64.deb
    checksum: '0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef'
```

Without a checksum, the source goes straight to APT. With one, the role downloads and verifies a
remote file before APT sees it, or hashes a managed-host file where it is. Files on the controller
are never copied.

APT decides whether a package is already installed; there's no `creates` check like the script
installers have. Use versioned URLs if the file behind a URL might change.

## Script installers

Use trusted installers that run without prompts. Install their interpreter and anything else they
need first, through an earlier channel or host preparation.

Linux scripts run as `default_user`, with `HOME` resolved from that account. Windows scripts run
with administrator privileges.

```yaml
default_user: example_user
install_app_linux_scripts:
  - name: vendor-tool
    url: https://vendor.example/install.sh
    creates: /home/example_user/.local/bin/tool
    interpreter: /bin/bash
    arguments: ['--install-dir', '/home/example_user/.local/bin', '--non-interactive']
install_app_windows_scripts:
  - name: vendor-tool
    url: https://vendor.example/install.ps1
    creates: 'C:\Program Files\Vendor Tool\tool.exe'
    arguments: ['-InstallDir', 'C:\Program Files\Vendor Tool', '-NonInteractive']
```

`creates` must be the absolute path of a file or directory the installer really installs, not an
Ansible marker. If it exists, the role skips the download and the script, even if the URL,
arguments or checksum have changed. If the installer succeeds but `creates` is still missing, the
role fails. This installs what's missing; it doesn't upgrade or repair.

Scripts are downloaded to a private folder under the Linux user's
`~/.cache/sys-admin-install-app/scripts`, or to administrator-only staging on Windows. They run with
that account's privileges, not in a sandbox. PowerShell scripts run with
`-NoProfile -NonInteractive -File`, without changing the execution policy.

## Checksums and check mode

Replace the sample digest with one you got independently. A mismatch fails before that entry runs
or installs, with no fallback to the unverified file. Without a checksum, the role trusts the
source as it is at the time, including URLs whose content changes. HTTPS certificate checks stay
on. A script's checksum covers the script itself, not what it downloads or the version it installs.

In check mode the role only checks whether each script's `creates` path exists; it doesn't
download or run anything. Checksummed remote Debian entries skip APT, because nothing has been
downloaded and verified. A missing file, or a tool a real run would install first, can make the
predictions incomplete or fail the check. Check mode isn't a dry run of the installers.

Download, interpreter and package-manager errors fail the run rather than quietly skipping an
application.
