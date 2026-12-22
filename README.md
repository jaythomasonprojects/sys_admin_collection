# jaythomasonprojects.sys_admin

I put these Ansible roles together so I could reuse them across the Windows and
Linux workstations I manage at work and at home. You can use individual roles in
your own playbooks to install applications, configure SSH or keep clocks in sync.

**[Browse the role catalogue](roles/README.md)**

## Install the collection

On your controller, use Ansible with ansible-core 2.18 or later. Install the
collection from Ansible Galaxy:

```bash
ansible-galaxy collection install jaythomasonprojects.sys_admin
```

The published version may differ from this checkout. Check the documentation for
the version you install.

See the [changelog](CHANGELOG.rst) for release changes.
