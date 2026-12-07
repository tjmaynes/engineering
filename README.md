# engineering

Versioned engineering standards for personal software projects and AI-assisted
software development. The template is consumer-agnostic and supports both
public and private repositories.

## Ownership

- `template/AGENTS.md.jinja`: canonical shared agent policy.
- `template/.github/`: shared CI and pull request conventions.
- `.copier-answers.yml` in consumers: template source, revision and answers.
- `AGENTS.local.md`, `Justfile`, `scripts/ci-setup.sh`, and any Nix files in consumers:
  repository-owned implementation. The template does not overwrite these files.

The template intentionally contains no executable Copier tasks or migrations.
Keep secrets, private host details and client data out of all generated files.
Do not identify private consumer repositories in public documentation, templates,
examples, tests, issues, pull requests, commit messages, or CI logs. Use synthetic
project names in tests and examples. Keep any private consumer inventory and
rollout plans in access-controlled storage outside this repository. Each consumer
records only its own configuration; never distribute a cross-repository inventory.

## Prerequisites

Git, uv, Python 3.12 and Just. Copier is pinned to 9.11.3.

For Nix users, the repository provides a development shell for Linux and macOS
on x86-64 and ARM64. It pins the Nixpkgs source revision and provides Git, Just,
uv and Python 3.12. On a machine with Nix and flakes enabled, run:

```sh
nix flake lock
nix develop -c just check
```

Review and commit the Nix-generated `flake.lock`. Do not hand-edit it. The
initial shell has not yet been evaluated on a Nix-enabled machine. The first
check also needs network access or a populated uv cache to obtain the pinned
Copier and pytest versions and their dependencies. Nix pins the shell toolchain;
the Python transitive dependencies are not yet locked.

Without Nix, install the same prerequisites and use `just check` directly.
Consumer repositories retain their own language-specific toolchains and Nix
configuration.

## Validate the template

```sh
just check
```

CI runs the same command. Tests exercise Copier generation, adoption and versioned
updates with temporary Git repositories; no live repository is touched.

## Release and adopt

After reviewing the template, committing it and passing CI, tag the initial
release `v0.1.0` and push the tag. Tag releases immutably.

In a consuming repository, start from a clean working tree and create a branch:

```sh
git switch -c chore/adopt-engineering
uvx --from copier==9.11.3 copier copy --vcs-ref v0.1.0 gh:tjmaynes/engineering .
```

If a template-owned file already exists, first preserve its repository-specific
content in `AGENTS.local.md` or another appropriate local file. Review Copier's
conflict prompts. Do not use `--overwrite` blindly. Review the generated changes
and commit the answers file together with the generated files. Never edit the
answers file manually.

Before merging, implement `just check` using actual project quality gates and
ensure dependencies can be installed noninteractively. If necessary, create a
repository-owned `scripts/ci-setup.sh` to install the project's toolchain and
locked dependencies. If the existing repository uses Make (such as `config`),
add a thin Just adapter or agree on a different contract before adopting CI.
The example Justfile is intentionally incomplete and must be adapted.

CI is distributed as a local workflow rather than calling a private repository
from a public repository. This keeps public consumer CI independent of access to the central template. If engineering later becomes public, a pinned
cross-repository reusable workflow may be appropriate. Configure GitHub branch
protection/rulesets separately to require the `Engineering checks / check` job
(use the exact check name shown by GitHub). Do not remove existing stronger gates.

## Update an existing consumer

From a clean, committed working tree on a review branch:

```sh
uvx --from copier==9.11.3 copier update --defaults --conflict inline
```

Resolve conflicts, review the diff, run `just check`, and commit through a pull
request. Copier tracks the previous template version; it is not a continuous
policy enforcement engine. Do not assume an update passed until CI succeeds.
Private template access is required on the machine performing the update, not
on consumer CI or during ordinary Codex Cloud tasks.

## Codex Cloud

Configure each eligible repository to install Just and its own locked
dependencies using its environment setup. Keep shared `AGENTS.md` in the
repository so it is available without fetching a private policy repository.
Use `just check` for validation in local development, CI, and Codex Cloud.
Do not give cloud agents production credentials for routine coding tasks.

## Next milestones

1. Verify template CI and release v0.1.0.
2. Adopt on a pilot branch in an eligible consumer repository.
3. Expand adoption without weakening existing repository-specific safety rules.
4. Add release-driven update PR automation and drift checks if justified.
   Keep private consumer identities and credentials out of public automation,
   logs and release metadata.

The Nix development shell is implemented; generating the lockfile and evaluating
it remain outstanding. Remote update automation and branch rules are not yet
implemented. No centralized private CI dependency or new policy engine is needed
for the first version.
