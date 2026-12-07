# Engineering repository instructions

Read `template/AGENTS.md.jinja` for the shared engineering policy. This repository
owns that policy and the template files; consumers own their implementation and
project-specific configuration. Keep the template technology agnostic.

Run `just check` before submitting changes. Test both generation and upgrades
using temporary Git repositories. Do not modify live consumer repositories or
publish releases without an explicit request. Do not introduce template tasks,
migrations or hooks that execute arbitrary code without an explicit review.

Keep shared policies, tests and examples consumer-agnostic. Never identify private
consumer repositories in public artifacts or logs. Use synthetic project names
and keep private rollout inventories outside this repository.
