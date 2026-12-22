# Maintaining the collection

## Set up local tools

Run commands from the collection root in Bash. Create a Python environment and
install the controller tools and collection dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
source .envrc
ansible-galaxy collection install -r requirements.yml -p .ansible/collections
```

Source `.envrc` once in each shell. It selects the checkout's development
collection link before the installed dependencies. The virtual environment and
OpenSpec can be shared by worktrees using `scripts/setup_worktree.py`; installed
collections and the development link are local to each worktree.

## Verify changes

```bash
source .envrc
ansible-lint --offline .
yamllint .
```

The seven role directories are exact copies of the consuming playbooks source.
All behavioural validation belongs there, with no additional collection test
seams. Run relevant acceptance against the source before release and report
coverage that has not been verified. Local lint and archive checks do not
establish role behaviour.

## Release checks

Record the source revision and acceptance evidence, including coverage gaps.
Build once and record the archive digest. Compare all packaged role paths and
file contents with the functionally accepted source, including missing and extra
files. Inspect the archive for excluded local files. Install that exact archive
into an isolated collection path, compare its manifest, verify it offline and
discover its roles. Report source acceptance, file parity and isolated archive
checks separately: parity is not an installed-archive behavioural run.

For example, with a private temporary directory outside the checkout:

```bash
source .envrc
work=$(mktemp -d)
chmod 700 "$work"
ansible-galaxy collection build --output-path "$work"
version=$(sed -n "s/^version: '\(.*\)'/\1/p" galaxy.yml)
archive="$work/jaythomasonprojects-sys_admin-${version}.tar.gz"
sha256sum "$archive"
(
  export ANSIBLE_HOME="$work/ansible-home"
  export ANSIBLE_COLLECTIONS_PATH="$work/collections"
  export ANSIBLE_ROLES_PATH="$work/roles"
  ansible-galaxy collection install "$archive" --no-deps -p "$ANSIBLE_COLLECTIONS_PATH"
  cmp <(tar -xOf "$archive" FILES.json) \
    "$ANSIBLE_COLLECTIONS_PATH/ansible_collections/jaythomasonprojects/sys_admin/FILES.json"
  ansible-galaxy collection verify jaythomasonprojects.sys_admin --offline
  ansible-doc -t role -l jaythomasonprojects.sys_admin
)
```

Publish only the exact archive that passed these checks against accepted source.
Rebuild and repeat archive checks after collection changes; repeat source
acceptance when relevant source behaviour changes. Do not publish if acceptance
is incomplete.
