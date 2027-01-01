# Install packages

Use the project's documented setup, dependency tools, and configured registry or mirror. Run builds, Git, browsers, and language package managers as the task user. Install language dependencies in the project's environment or a user-owned directory. For browser tests, try the project's runner or an installed compatible browser first.

For a required system dependency on Debian or Ubuntu, check `id -u` in the same execution context. Use only a method the guest permits. The examples below install `jq`.

- As root, if system APT is available and permitted, run `apt-get update` followed by `DEBIAN_FRONTEND=noninteractive apt-get install -y --no-remove jq`.
- As a non-root user, confirm passwordless sudo for every command in the chosen path before running `sudo -n apt-get update`.
  - On managed guests with `NOSETENV`, run `sudo -n apt-get install -y --no-remove --download-only jq` so APT keeps the configured proxy for downloads. Then install from the cache with `sudo -n /usr/bin/env DEBIAN_FRONTEND=noninteractive /usr/bin/apt-get install -y --no-remove --no-download jq`. This requires permission to run that exact `env` command.
  - If sudo permits setting `DEBIAN_FRONTEND` directly for APT, use `sudo -n DEBIAN_FRONTEND=noninteractive apt-get install -y --no-remove jq` instead.
- On legacy guests that authorize only `/usr/local/bin/cloud-agent-packages`, check that it is executable and use its `update` and `install jq` subcommands. Prefix both with `sudo -n` if non-root.
- If you can't confirm a permitted method, use a project-supported user-local alternative or report the missing dependency.

The noninteractive frontend accepts debconf defaults. If a package needs other answers, follow the project's documented preseeding steps before installing or report the missing configuration.

Use only the exact package names the project needs. Don't install local archives, add other APT options, change repositories, or remove packages. Run installed tools as the ordinary user. Keep the configured proxy, CA trust, and TLS verification in place.

Request sandbox approval for the specific command only when the guest already permits the install, the execution sandbox is blocking it, and policy allows the request. Approval cannot grant sudo. `environment_status` reports network and credential readiness and cannot confirm sudo access. Leave sandbox and sudo configuration intact. If installation is denied, use a supported user-local alternative or report the blocker.

For an explicit destination-policy denial, follow [Environment changes](environment-changes.md).

