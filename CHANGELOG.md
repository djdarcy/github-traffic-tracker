# Changelog

All notable changes to GitHub Traffic Tracker will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Fixed
- Count each successful named checkout step when estimating CI clones, rather
  than counting each job once; skipped steps no longer contribute (#49).

## [0.3.11-alpha] - 2026-06-23

Adopt the published `dazzle-preservelib` (L3 of the DazzleLib stack) and drop
the vendored copy of the preservation engine -- part of the stack-wide consumer
migration off vendored library copies. An import-only change: no user-facing
behavior or public API change.

### Removed
- **Vendored `ghtraf.lib.preserve_lib`** (a 12-file copy of preservelib). It was
  test-only dead weight: ghtraf's runtime uses `core_lib` + soft-imported
  `dazzle_filekit`, with no production import of `preserve_lib`.

### Changed
- The preservation smoke + executor-bridge tests now import the pip-installed
  `dazzle_preservelib` instead of the vendored copy. Its `FileCategory` /
  `ConflictResolution` enums are value-compatible with `core_lib`'s but are
  distinct objects (D5), so cross-boundary comparisons go by `.value`.

### Added
- `dazzle-preservelib>=0.8.0` to the `[dev]` extra (test-only; not a runtime
  dependency).

## [0.3.10-alpha] - 2026-04-10

Fix `ghtraf create --files-only --configure` substitution bug, derived
field KeyError, style cleanup, and make the package installable via
`pip install` without `--pre` (first install-without-pre release in
the 0.3.x series).

### Fixed
- **`--files-only --configure` was a no-op** (#75, PR #76) — the
  `_run_files_only` function never checked `args.configure_files`, so
  running `ghtraf create --files-only --configure` copied templates but
  never substituted placeholders (`PLACEHOLDER`, `OWNER/REPO`,
  `USER/GISTID`). Now reads `.ghtraf.json` after deploying files and
  runs `configure_dashboard`, `configure_readme`, `configure_workflow`.
  Credit to @TheCodingDragon0 for the fix. Issue #75 stays open for
  remaining first-run UX work.
- **`--files-only --configure` crashed with `KeyError: 'display_name_html'`**
  — `.ghtraf.json` only persists raw fields (`display_name`, `owner`, etc.),
  but `configure_dashboard` expects derived fields (`display_name_html`,
  `gh_username`) that are computed at runtime in the main `run()` path.
  `_run_files_only` now recreates these fields from the persisted config
  before calling configure, falling back to `owner` for `gh_username` if
  the GitHub CLI can't resolve it.
- Added regression test `test_files_only_with_configure_substitutes_placeholders`
  in `tests/test_create.py` to prevent this from recurring.
- **`pip install github-traffic-tracker` silently skipped all 0.3.x
  releases** — the previous versions all published as PEP 440
  pre-releases (e.g., `0.3.9a0`) which pip hides by default. As a
  quick fix, `PHASE = None` in both version files now so
  `get_pip_version()` returns `"0.3.10"` instead of `"0.3.10a0"`.
  `PROJECT_PHASE = "alpha"` added for future display-version work.
  Proper fix tracked in #52 (three-field version model from TeeClip)
  and #77 (port `scripts/` as a git subtree from `git-repokit-common`).

### Changed
- Post-install hint ("Tip: Re-run with --configure") now explicitly
  guards on `not args.configure_files` with a comment, so the
  mutually-exclusive behavior with the configure path is self-documenting
- `create.py` style cleanup: `import json` moved to top-of-file with
  other stdlib imports, dropped `_json` alias, replaced
  `getattr(args, 'configure_files', False)` with direct attribute access
- `workflowVersion` bumped to 0.3.10
- Version bump 0.3.9 -> 0.3.10 (364 tests passing, +1 regression test)

## [0.3.9-alpha] - 2026-04-10

Dashboard branding tweaks and template sync.

### Fixed
- **Template out-of-sync with live dashboard** — `.ghtraf-heading img`
  `top: -0.05em` was left over from design iteration; corrected to
  `-0.16em` to match the live dashboard baseline alignment.

### Changed
- Tightened heading spacing: removed stray space between GHTraf banner
  image and "Project Statistics" text in `h1`
- `workflowVersion` bumped to 0.3.9
- Version bump 0.3.8 -> 0.3.9

## [0.3.8-alpha] - 2026-03-24

Bump Actions dependencies to Node.js 24, add dashboard attribution.

### Changed
- `actions/github-script` v7 -> v8 (Node.js 24, fixes deprecation warning)
- `actions/upload-artifact` v4 -> v7 in publish workflow
- `actions/download-artifact` v4 -> v8 in publish workflow
- `workflowVersion` bumped to 0.3.8
- Version bump 0.3.7 -> 0.3.8

### Added
- **GHTraf branding** in dashboard — banner image (icon + wordmark) in
  h1 heading next to "Project Statistics", and "Powered by GHTraf"
  circular badge in footer (66% opacity, solid with blue glow on hover).
  Footer text attribution shows version from `state.workflowVersion`.
  Applied to both live dashboard and template.
- GHTraf logo, banner, and icon assets (`docs/images/`), included in
  template package for consumer deployments

### Fixed
- Template tests updated for new image assets (file count 4 -> 7) and
  intentional GTT attribution links (excluded from placeholder check)

## [0.3.7-alpha] - 2026-03-24

Empirically validated organic clone formulas (Issue #49) — Pages build detection,
one-time backfill, workflowVersion tracking, and published research report.

### Added
- **Pages build detection** in CI clone counter — `pages build and deployment`
  runs produce 1 hidden clone each, now counted in `ciCheckoutsToday`. Validated
  by 14-experiment CI Clone Testbed (Issue #49, 22 days, RMSE 0.0000).
- **`workflowVersion` stamp** in state.json — tracks which workflow version
  produced the data. Enables future `ghtraf verify` (Issue #38) to detect
  stale workflows in consumer repos.
- **One-time Pages backfill** — on first run after upgrade, re-queries stored
  `ciCheckouts` dates (up to 31 days) for Pages builds and corrects totals.
  Guarded by `workflowVersion < "0.3.7"`, runs exactly once.
- **Public research report** (`docs/ci-clone-research.md`) — methodology,
  findings, formulas, and known limitations from the 14-experiment testbed.
  First known empirical validation of how GitHub counts CI clones.
- **Formula verification script** (`tests/one-offs/verify_formula_rmse.py`) —
  Python numerical validation of proportional+ceiling vs unique_per_day across
  all 14 experiments plus edge case scenarios.
- **Experiments 12-13** — clean replication of Days 2 and 5 after removing
  Pages contamination from Days 10-11.
- **`scripts/seed_history.py`** — new-install helper that backfills
  `dailyHistory` from GitHub's 14-day traffic API window. ROW-level
  operation (creates entries for missing days); complements the
  COLUMN-level `backfill_stats_fields.py` (patches fields on existing
  entries). Supports `--write` to apply, dry-run by default. Reads
  config from `.ghtraf.json` or explicit `--gist-id --owner --repo`.
- **`tests/one-offs/star_radar_poc.py`** — proof-of-concept for
  cross-repo star delta tracking (Issue #69). Collects stargazer data
  across all user + org repos via GitHub GraphQL API with daily/weekly
  aggregation and snapshot comparison.

### Fixed
- **Dev tab organic clone divergence** — Dev tab used old global subtraction
  (`totalClones - totalCiCheckouts`) instead of delta-accumulated
  `state.totalOrganicClones` (Schema v3). Now uses v3 value with fallback
  to global subtraction for pre-v3 state files. Uses `!= null` check (not
  `||`) to correctly handle `totalOrganicClones: 0`.
- **Observer "Argument list too long"** — testbed observer workflow failed
  after 17 observations when base64-encoded payload exceeded OS arg limit.
  Fixed with `jq --rawfile` and `curl -d @file`.
- **analyze.py delta computation** — switched to per-day absolute counts.

### Changed
- `ciRunsWithCheckouts` now includes Pages builds (1 identity per day)
- Template workflow synced with all changes
- Testbed observer workflow disabled (experiments complete)
- Version bump 0.3.6 -> 0.3.7

### Research Findings (Issue #49)
- 1 `actions/checkout` = exactly 1 clone (confirmed across all configurations)
- `GITHUB_TOKEN` = 1 unique cloner per UTC day regardless of run count
- PAT = separate unique identity from `GITHUB_TOKEN`
- Pages build = 1 hidden clone per build (invisible to checkout-only detection)
- Proportional+ceiling formula: RMSE 0.0000 with Pages detection (14 experiments)
- unique_per_day formula: RMSE 0.2673 (fails on PAT case)
- Decision: keep proportional+ceiling, add Pages detection

## [0.3.6-alpha] - 2026-03-03

PEV retrofit of files path — `--files-only` now uses plan-execute pattern end-to-end.

### Changed
- **Files path PEV** — `_run_deploy_templates()` replaced by plan-execute flow:
  `plan_files()` builds a Plan via `scan_destination()`, `make_files_executor()`
  handles copy/skip/overwrite/ask, `execute_plan()` runs it with topological sort.
  `--dry-run` renders the plan without executing (PEV owns dry-run).
- **configure.py dry_run removed** — `configure_dashboard()`, `configure_readme()`,
  `configure_workflow()`, `apply_replacements()` no longer accept `dry_run` parameter.
  PEV is the sole dry-run mechanism; domain functions always do real work.
- **Overwrite prompt improved** — Added "skip all" option (`s`) alongside "all yes"
  (`a`). Prompt now shows `(default: skip)` hint for clarity.

### Added
- `plan_files()` — builds Plan from `scan_destination()` file comparison results
- `make_files_executor()` — executor closure with `overwrite_all`/`skip_all` state
- 16 new tests: TestPlanFiles (8), TestFilesExecutor (7), template_src fixture
- Test count: 351 → 363 (+15 new, -3 removed dry_run tests)

### Removed
- `src/ghtraf/commands/init.py` — 14-line re-export shim (no longer needed)
- 3 `test_dry_run_preserves_file` tests from test_configure.py (dead code after PEV)

## [0.3.5-alpha] - 2026-03-03

Merge `ghtraf init` into `ghtraf create --files-only` — single command for all setup.

### Changed
- **init → create merge** — All init functionality absorbed into `create.py`.
  `ghtraf init` replaced by `ghtraf create --files-only`. Functions moved
  verbatim (TEMPLATE_FILES, _discover_repo_dir, _get_template_root,
  _prompt_overwrite, _run_deploy_templates). No behavioral change beyond
  banner text.
- `init.py` reduced to 14-line re-export shim for backward compatibility
- `cli.py` only registers `create` (init removed from `_discover_commands()`)
- `--files-only`, `--force`, `--skip-existing` flags added to create parser

### Added
- 5 new tests in `test_create.py`: dispatch isolation (no mock_gh needed),
  dry-run via create parser, --force overwrite, cloud-path regression guard,
  init subcommand rejection
- Test count: 346 → 351 (+5 new)

### Removed
- `ghtraf init` subcommand (replaced by `ghtraf create --files-only`)

## [0.3.4-alpha] - 2026-03-03

Finish #59 output overrides, integrate preserve_lib as executor backend.

### Added
- **preserve_lib** (`src/ghtraf/lib/preserve_lib/`, 12 files, 8,687 lines) —
  Full port from preservelib. Manifest-tracked, hash-verified, metadata-preserving
  file operations. Provides PEV stages 5-6 (verify + rollback) for the
  plan-execute architecture. FileCategory/ConflictResolution enums linked to
  core_lib (single source of truth via Python `is` identity).
- 27 preserve_lib smoke tests (`test_preserve_lib.py`) — enum identity, hash
  operations, verification, metadata collection, file comparison, destination
  scanning, manifest structure, verification types
- 8 executor bridge integration tests (`test_executor_bridge.py`) — end-to-end
  scan → plan → execute → verify composability, dry-run, dependency chains,
  failure propagation, hash roundtrip, tamper detection

### Changed
- `print_*()` functions accept `level=` and `channel=` keyword-only params
  for caller-specified overrides (completes #59 acceptance criteria)
- `create.py` calls `set_channel_fd('setup', sys.stdout)` — first real use of
  per-command channel FD overrides
- 9 new output tests for level/channel overrides and set_channel_fd usage
- Version bump 0.3.3 → 0.3.4
- Test count: 311 → 346 (+35 new)

## [0.3.3-alpha] - 2026-03-02

Plan-execute infrastructure — core_lib and plan_lib as DazzleLib candidates.

### Added
- **core_lib** (`src/ghtraf/lib/core_lib/`, 3 files) — Types-only library with
  zero internal dependencies. Action (string IDs, `"category:operation:target"`),
  ActionResult, Plan (with validate/query methods), ConflictResolution (7 modes),
  FileCategory (4 categories), ErrorPolicy type alias. PlanRenderer as
  `typing.Protocol` (@runtime_checkable) for structural subtyping.
- **plan_lib** (`src/ghtraf/lib/plan_lib/`, 4 files) — Execution library:
  `execute_plan()` with Kahn's algorithm for topological sort of depends_on
  relationships, configurable error policy (fail_fast, skip_deps, continue),
  dry-run mode. DefaultTextRenderer with ANSI color codes and OutputManager
  DI (falls back to print). `file_ops.py` bridges dazzle_filekit for hash-based
  file comparison via FileComparison and scan_destination(), with stdlib fallback.
- 33 core_lib tests (`test_core_lib.py`) — Action identity, Plan validation,
  query methods, enum completeness, Protocol compliance
- 42 plan_lib tests (`test_plan_lib.py`) — execute_plan with all 3 error
  policies, dependency DAG, dry-run, exception handling, renderer output,
  file_ops with real filesystem
- 8 end-to-end composability tests (`test_plan_lib_composability.py`) —
  fresh install, force overwrite, skip existing, dry-run, API with dependency
  failure propagation, serialization round-trip

### Changed
- Version bump 0.3.2 → 0.3.3
- Test count: 227 → 303 (+76 in 2 files, +8 in one-offs)

## [0.3.2-alpha] - 2026-03-02

Unify output system — channel-owned FDs, graduated quiet axis, block text.

### Changed
- **output.py rewrite** (#59) — All `print_*()` functions now route through
  `OutputManager.emit()` with per-function semantic levels. Removed the
  `_should_print()` gate (which had a -QQ dead zone); replaced with
  graduated quiet axis: `-Q` hides hints, `-QQ` hides info/ok/skip/dry/
  step/banner, `-QQQ` hides warnings, `-QQQQ` hard wall. Added `file=`
  parameter for per-message FD override. New functions: `print_info()`,
  `print_banner()`.
- **4-layer FD resolution** in `log_lib/manager.py` — `file=` on emit() >
  `set_channel_fd()` > `channel_fds` init dict > manager default. String
  sentinels `'stdout'`/`'stderr'` resolved at call time for pytest capsys
  compatibility.
- **Channel FD configuration** — GTT configures general/hint → stdout,
  everything else → stderr via `GTT_CHANNEL_FDS` dict in `channels.py`.
  `configure_gtt_channels()` returns FD mapping passed to `init_output()`.
- **Raw print() migration** — All remaining `print()` calls in `gh.py`,
  `create.py`, `init.py`, `configure.py`, `gist.py` replaced with
  `print_info`/`print_error`/`print_banner`.
- **Block text consolidation** — Repetitive line-by-line `print_*()` calls
  consolidated into single multi-line calls using `\n` string concatenation
  with content aligned to the opening quote column.
- `log_lib/channels.py` — `fd` field added to `ChannelConfig` dataclass
- `test_output.py` rewrite — 24 tests (was 16): graduated quiet axis,
  channel FD routing, FD resolution order, format tests for new functions
- `test_init.py` — check both stdout+stderr for walkup warning
- Version bump 0.3.1 → 0.3.2
- Test count: 219 → 227 (+8)

### Fixed
- Variable shadowing bug in `create.py`: `configure = 'yes'...` shadowed
  the `configure` module import; renamed to `will_configure`

## [0.3.1-alpha] - 2026-02-28

`ghtraf init` command, output bridge with THAC0 quiet axis, and domain hints.

### Added
- **`ghtraf init`** (#28) — Copy workflow and dashboard templates from the
  installed package into a target repository. Supports `--force` (overwrite
  without prompting), `--skip-existing` (only copy new files), `--dry-run`
  (preview), and interactive per-file overwrite prompt `[y/N/a(ll)]`.
  Uses `importlib.resources.files()` for cross-platform template access.
  Repo discovery priority: `--repo-dir` → `.ghtraf.json` walk-up → `.git`
  walk-up → cwd.
- **Domain hints** (`src/ghtraf/hints.py`) — 5 contextual tips registered
  at import: `setup.dry_run`, `setup.configure`, `api.rate_limit`,
  `config.remember`, `setup.pat`. Result-context hints fire at verbosity 0,
  verbose-context hints at level 1+. Hints dedup per session.
- **output.py THAC0 bridge** (#16) — `print_*()` functions (`print_ok`,
  `print_warn`, `print_step`, `print_dry`, `print_skip`) now respect the
  quiet axis via `_should_print()` gate. Suppressed at `-QQQ`, silent at
  `-QQQQ`. `print_error()` routes through `OutputManager.error()` (shown
  at `-QQQ`, suppressed only at hard wall `-QQQQ`).
- **Re-exports** in `output.py` — `OutputManager`, `init_output`,
  `get_output`, `Hint`, `register_hint`, `register_hints`, `get_hint`,
  `trace` importable from `ghtraf.output` for convenience.
- 14 init command tests (`test_init.py`) — template copying, parent dir
  creation, dry run, skip existing, force overwrite, default prompts,
  4-tier repo discovery
- 13 hint tests (`test_hints.py`) — registration, categories, context
  firing, dedup, hard wall suppression
- 12 output bridge tests (`test_output.py`) — quiet axis at -1/-2/-3/-4,
  error routing to stderr, re-export verification
- 3 CLI integration tests (`test_cli.py`) — init help, init in listing,
  init entry point via subprocess

### Changed
- `cli.py` — `init` command registered in `_discover_commands()`, hints
  imported after `init_output()`
- `create.py` — 3 `hint()` calls added: `config.remember` after setup
  complete, `setup.configure` after configure suggestion, `setup.pat`
  after PAT guidance
- `output.py` prompt error case uses `print_error()` instead of raw print
- Version bump 0.3.0 → 0.3.1
- Test count: 169 → 210 (+41)

## [0.3.0-alpha] - 2026-02-28

THAC0 verbosity system — structured diagnostic output with named channels.

### Added
- **THAC0 verbosity system** (#14, #15) — Port of the structured output
  system from Prime-Square-Sum. Single-axis verbosity dial (`-v`/`-vv`/`-vvv`
  to increase, `-Q`/`-QQ` to decrease) plus named output channels (`--show
  api:2`) for selective diagnostics without noise from unrelated subsystems.
- **log_lib** (`src/ghtraf/lib/log_lib/`, 6 files) — OutputManager singleton,
  `emit()`/`hint()`/`error()` methods, channel spec parsing, hint registry,
  `@trace` decorator. DazzleLib release candidate — identical across projects,
  uses relative intra-package imports for zero-sed portability.
- **help_lib** (`src/ghtraf/lib/help_lib/`, 4 files) — HelpContent dataclass,
  HelpBuilder, formatters (Example/Tip/Compact/Tutorial), content registry.
  DazzleLib release candidate.
- **GTT channel config** (`src/ghtraf/channels.py`) — 8 named channels: `api`,
  `config`, `gist`, `setup`, `general`, `hint`, `error`, `trace`. Channel
  descriptions and opt-in set (trace only). Keeps log_lib project-agnostic.
- **29 log_lib tests** (`tests/test_log_lib.py`) — OutputManager, emit levels,
  channel filtering, hints, @trace, channel state isolation via autouse fixture.
- **5 new CLI tests** — `-vv` stacking, `-Q`/`-QQQ`, `--show` with channel
  spec, bare `--show` channel listing.
- `emit()` calls in `create.py` — setup, api, gist, config channels wired as
  proof-of-concept. `-v` shows 7 level-1 messages, `-vv` adds 4 level-2
  messages with config detail and gist IDs.

### Changed
- `--verbose` flag from `store_true` to `count` (enables `-v`/`-vv`/`-vvv`)
- Added `-Q`/`--quiet` (count) and `--show` (channel spec) global flags
- `.gitignore` — `!src/ghtraf/lib/` negation to unblock lib/ directory from
  Python packaging `lib/` pattern
- Version bump 0.2.9 → 0.3.0

## [0.2.9-alpha] - 2026-02-28

CI clone testbed — 12-experiment research framework to empirically determine
how GitHub's Traffic API counts clones from Actions workflows (#49).

### Added
- **CI clone testbed** (`tests/research/ci-clone-counting/`) — controlled
  experiment suite using a private repo (`djdarcy/gtt-ci-clone-testbed`)
  created entirely via GitHub API to ensure zero clone contamination.
  A zero-contamination observer (curl + Contents API, no `actions/checkout`
  or `git push`) captures daily Traffic API snapshots.
- **12 experiments** (one per UTC day) test progressively harder questions:
  - Day 0: Baseline — does API-only setup register zero clones?
  - Day 1: No checkout — does a bare workflow produce clones?
  - Day 2: Single checkout — is 1 `actions/checkout` = exactly 1 clone?
  - Day 3: Fetch depth — does `fetch-depth=0` differ from shallow?
  - Day 4: Double checkout — 2 checkout steps in 1 job = 1 or 2 clones?
  - Day 5: Matrix 3x3 — 9 jobs x 1 checkout = how many clones/uniques?
  - Day 6: Multi-run — 3 dispatches same day = 3 clones, 1 unique?
  - Day 7: Manual clone — human `git clone` calibration (+1, +1)
  - Day 8: PAT vs GITHUB_TOKEN — different auth = different identity?
  - Day 9: Pages build — does Pages deployment add hidden clones?
  - Days 10-11: Replication — repeat Days 2 and 5 for reproducibility
- **5 candidate formulas** scored by RMSE against observed deltas:
  `current_1to1`, `multiplier_1.5x`, `multiplier_2.0x`, `unique_per_day`,
  `unique_per_wf`. Winner becomes the basis for GTT's organic clone formula.
- **`run_experiment.py`** — daily launcher with UTC timing safety checks
  (cutoff at 10 PM UTC), 20-hour minimum spacing, same-UTC-day guard,
  special-case handling for multi-dispatch (Day 6), manual clone (Day 7),
  PAT/token dual-dispatch (Day 8), and Pages setup (Day 9). Tracks all
  trigger timestamps in `experiment_state.json` for precise correlation.
- **`run_experiment.bat`** — Windows batch wrapper for desktop shortcut
- **`analyze.py`** — pulls observer data from testbed repo via `gh api`,
  joins experiment state + observations + formula predictions in memory
  (never modifies input files), computes per-formula errors and RMSE
  rankings. Supports `--pull`, `--report`, `--summary`, `--experiment`,
  `--json` flags.
- **`manifest.json`** — experiment schedule definition (12 entries)
- **12 experiment JSON definitions** (`data/experiments/exp-00` through
  `exp-11`) — each contains hypothesis, actions, and formula predictions.
  Observed fields stay null; all derived values computed in memory.
- **12 workflow YAML files + observer** (`testbed-workflows/`) — local
  copies of workflows deployed to testbed repo via Contents API
- **Testbed repo README** (`testbed-repo-files/README.md`)
- **Research README** — end-to-end process guide covering daily
  experiments, analysis pipeline, publication steps, data integrity
  safeguards, and candidate formula descriptions

### Changed
- `.gitignore` — research testbed exclusions (`experiment_state.json`,
  `observations.json`, `results/`); exception for `exp-08-pat-vs-token`
  files caught by the `*token*` security pattern
- `pytest.ini` — `research` added to `norecursedirs` so pytest skips
  research scripts
- Version bump 0.2.8 → 0.2.9

## [0.2.8-alpha] - 2026-02-28

PyPI publishing infrastructure and version sync tooling.

### Added
- **PyPI publish workflow** (`.github/workflows/publish.yml`) — trusted
  publisher (OIDC) workflow triggered on version tag push (`v*`). Three-job
  design: build → publish-main → publish-alias, with `environment: pypi`
  approval gate before each upload.
- **`ghtraf` alias package** (`packages/ghtraf-alias/`) — thin wrapper
  that depends on `github-traffic-tracker`. `pip install ghtraf` and
  `pip install github-traffic-tracker` both install the same tool.
- **`sync-versions.py`** (`scripts/`) — single script that propagates
  version from `version.py` to `src/ghtraf/_version.py` (components +
  `__version__` string) and `packages/ghtraf-alias/pyproject.toml`
  (PEP 440 conversion). Supports `--bump`, `--set`, `--check`, `--auto`.
  Replaces `update-version.sh` for all version management.
- Trove classifiers on main `pyproject.toml` for PyPI discoverability
- PyPI and Release Date badges in README
- Alpha warning and Current Status section in README (#50)

### Changed
- Git hooks (`pre-commit`, `post-commit`) now call `sync-versions.py`
  instead of `update-version.sh`, syncing all version files at once
- License format: TOML table → SPDX expression string (setuptools
  deprecation fix)
- `update-version.sh` renamed to `.bak` (superseded by `sync-versions.py`)
- Version bump 0.2.7 → 0.2.8

## [0.2.7-alpha] - 2026-02-28

Gist naming convention for discoverability.

### Changed
- **Gist naming convention** (#48) — Gist descriptions now use
  `[GTT] owner/repo · badges` and `[GTT] owner/repo · archive` format.
  The `[GTT]` prefix enables visual scanning and programmatic filtering
  (`gh api gists --jq '.[] | select(.description | startswith("[GTT]"))'`).
  Applied to both `gist.py` and `setup-gists.py`.
- Version bump 0.2.6 → 0.2.7

### Added
- One-off gist rename script (`tests/one-offs/rename_gists.py`) —
  discovers GTT gists by file signature, renames to `[GTT]` convention.
  Supports `--dry-run` and reports placeholder gists separately.
- One-off gist backup script (`tests/one-offs/backup_placeholder_gists.py`) —
  backs up all placeholder gists before cleanup.
- One-off gist cleanup script (`tests/one-offs/cleanup_placeholder_gists.py`) —
  two-phase verify-then-delete with abort-on-suspicious default.
- 3 e2e gist round-trip tests (`test_gist_e2e.py`) — create, verify,
  update, and delete real gists via API. Run with `pytest -m e2e`.
- 2 new gist unit tests — archive description format + internal
  archive.json description unchanged (138 total: 135 unit + 3 e2e)

### Fixed
- **Test mock leak creating ghost gists** — `conftest.py` patched
  `ghtraf.gh.run_gh` but `gist.py` had already imported `run_gh` into
  its own namespace via `from ... import`. Two non-dry-run tests hit the
  real API on every `pytest` run, creating 4 orphan gists each time.
  Fixed by also patching `gist_mod.run_gh` directly.
- `pytest.ini` excludes e2e tests from default run (`-m "not e2e"`)

## [0.2.6-alpha] - 2026-02-28

Package-embed templates and dashboard bug fixes.

### Added
- **Package-embedded templates** (#27) — Dashboard, README, and workflow
  templates shipped in `src/ghtraf/templates/` with placeholder tokens for
  `configure.py` round-trip. Enables `ghtraf init` to copy clean templates
  without GTT-specific values.
- Favicon (`docs/stats/favicon.svg`) — SVG chart icon for dashboard tab
- 40 new template tests (`test_templates.py`) — structure verification,
  placeholder presence, GTT-value absence, bug-fix regression, pyproject
  glob, and configure round-trip (133 total tests)

### Fixed
- **Community Trends negative y-axis** (#25) — `beginAtZero: false` on the
  community chart's left y-axis caused -1 display when all star values were 0.
  Changed to `beginAtZero: true`.
- **Organic clone formula divergence** — Live dashboard still used inline
  `totalClones - totalCiCheckouts` (old formula) instead of accumulated
  `state.totalOrganicClones` (new field from v0.2.2). Updated two locations
  in `docs/stats/index.html`.

### Changed
- `pyproject.toml` template glob: `templates/*` → `templates/**/*` (recursive)
- `src/ghtraf/_version.py` synced to PATCH=6 (was stuck at PATCH=0 since v0.2.0)
- Version bump 0.2.5 → 0.2.6

## [0.2.5-alpha] - 2026-02-28

Fix zero-traffic days missing uniqueClones/uniqueViews in dailyHistory.

### Fixed
- **Zero-traffic days missing unique fields** — The Traffic API only returns dates
  with non-zero clone/view counts. For zero-traffic days, the API simply omits the
  date from its response, so `clonesByDate[date]` is `undefined` and the v0.2.4 fix
  (`!== undefined` check) correctly skipped writing. Added a backfill pass after the
  merge loop: any dailyHistory entry within the API's 14-day window that still has
  `uniqueClones === undefined` gets set to 0, because "not in API response" means
  "zero traffic" — not "no data collected."

- **Dashboard projection gap for US-timezone users** — `projectTrailingZeros()`
  only projected when the last entry was "today" (UTC). For US users viewing after
  midnight UTC (7pm EST / 4pm PST) but before the 3am UTC workflow run, the last
  entry is "yesterday" and no projection fired — chart lines dropped to zero at the
  right edge. Now projects when the last entry is today OR yesterday.

### Changed
- License badge color `blue` → `darkgreen` (matches Python badge)
- Version bump 0.2.4 → 0.2.5

## [0.2.4-alpha] - 2026-02-27

Fix false-zero suppression and badge color refresh.

### Fixed
- **Unique clones/views false-zero suppression** — The `> 0` gate rejected
  valid zero values from the Traffic API within its 14-day window, omitting
  `uniqueClones`/`uniqueViews` fields entirely for zero-traffic days. Changed
  to `!== undefined` so zero means "no visitors" (stored) vs undefined means
  "no data collected" (gap). Math.max still prevents overwriting real values.

### Changed
- README badge colors: Python badge `darkgreen` (was blue), license badge
  consistent casing, platform badge drops `.svg` suffix

## [0.2.3-alpha] - 2026-02-27

Patch: organic double-count guard, mermaid rendering fix, missing changelog.

### Fixed
- **Organic double-count guard** — First run after v2→v3 schema migration
  could double-count today's organic clones (migration seeds `totalOrganicClones`
  from `dailyHistory` which may include today, then accumulation adds today again
  because `_previousOrganicToday` was `undefined` → `0`). Now skips accumulation
  on first run when `_previousOrganicToday` is undefined.
- README Mermaid diagram — `\n` replaced with `<br/>` for correct rendering
  on GitHub (literal `\n` displayed as text instead of line breaks)

### Added
- Missing CHANGELOG entry for v0.2.2-alpha
- Early-dev note in CLAUDE.md — skip deprecation formalities during alpha

## [0.2.2-alpha] - 2026-02-27

Schema v3 organic clones, downstream port, and community health files.

### Fixed
- **Organic clone badge math** — Per-day organic accumulation (`totalOrganicClones`)
  replaces global subtraction (`totalClones - totalCiCheckouts`) which allowed
  phantom CI on zero-clone days to reduce organic below individual day values
- Backlink path resolution — `[[notes/bugs/filename|alias]]` wikilinks now
  resolve correctly alongside bare `[[filename]]` links in `generate-backlinks.py`
- `--validate` in `generate-backlinks.py` is non-fatal (graceful when
  obsidiantools not installed) and runs after normal output

### Added
- Schema v3 migration (section 2.5): computes `totalOrganicClones` from
  `dailyHistory` (takes max of per-day sum vs legacy global subtraction)
- Consolidated schema migration section 2.5 (v1→v2 and v2→v3 in one place)
- Sanity check for `totalOrganicClones` in totals repair section
- Per-day organic delta tracking (`_previousOrganicToday` state field)
- RepoKit community files: CODEOWNERS, FUNDING.yml, dependabot.yml,
  stale.yml, bug-report and feature-request templates, PR template
- GitHub Discussions badge in README header row

### Changed
- Badge output uses `state.totalOrganicClones` instead of inline subtraction
- Monthly archive uses `state.totalOrganicClones` for organic clone count

### Removed
- `setup.py` (replaced by `pyproject.toml` in v0.2.0)
- Inline v1→v2 migration blocks from clone/view sections (moved to 2.5)

## [0.2.1-alpha] - 2026-02-27

README redesign, workflow bug fix, and project documentation.

### Fixed
- **Badge totals stuck at zero** — The Traffic API returns 14 days of data
  including zero-count entries. The dedup logic marked all API dates as "seen"
  regardless of count, so when real traffic appeared on those dates in later
  runs, it was skipped. Replaced boolean `lastSeenDates` set with delta-based
  `lastSeenCloneCounts` / `lastSeenViewCounts` maps that track the last-seen
  count per date and only accumulate increases. Added totals sanity check to
  repair existing under-counted state data.
- Pre-repo noise in dailyHistory — Traffic API backfills 14 days of zeros
  before the repo existed. Now filtered out using `repoCreatedAt` from the
  GitHub API.

### Added
- `repoCreatedAt` and `trackingSince` date markers in state.json — distinguishes
  "pre-repo" (API noise) from "gap in collection" from "zero traffic"
- `docs/platform-support.md` — platform matrix, known issues, gh CLI install guide
- `ROADMAP.md` — phased roadmap with links to tracking issues

### Changed
- README rewritten with Mermaid diagram, two-tier badge layout (metadata +
  live demo), real Quick Start content, Badge Showcase table, Live Dashboards
- Version badge, Python 3.10+ badge, Platform badge added to README header
- Workflow `lastSeenDates`/`lastSeenViewDates` migrated to delta-based format
  (legacy fields retained for backward compatibility)

## [0.2.0-alpha] - 2026-02-27

`ghtraf` CLI package and test harness.

### Added
- `src/ghtraf/` package with `ghtraf create` subcommand
- Three-layer config: CLI flags > `.ghtraf.json` > `~/.ghtraf/config.json`
- 93-test pytest harness (mock-based, no API calls needed)
- `pyproject.toml` with entry points: `ghtraf`, `github-traffic-tracker`
- `tests/test-data/` immutable template fixtures, `tests/test-runs/` ephemeral output

### Changed
- `pytest.ini` — `norecursedirs` for test-data/test-runs, markers for slow/e2e

## [0.1.2-alpha] - 2026-02-27

Push trigger, script parameterization, setup-gists delegation.

### Added
- Workflow push trigger with concurrency group and 60-minute freshness check
- `setup-gists.py` delegation: imports `ghtraf.cli.main` if installed

### Changed
- `scripts/backfill_stats_fields.py` — parameterized with argparse CLI arguments
- `scripts/fix_expired_uniques.py` — parameterized with `--gist-id` argument
- `scripts/fix_overwritten_stars.py` — parameterized with `--gist-id`/`--repo`
- Moved `verify_stats_migration.py` to `tests/one-offs/`

## [0.1.1-alpha] - 2026-02-26

Setup tooling, project configuration, and dog-fooding — the project now tracks its own traffic.

### Added
- `setup-gists.py` — general-purpose onboarding script for any GitHub repo
  - Creates badge gist (public, 5 files) and archive gist (unlisted)
  - Sets repo variables (`TRAFFIC_GIST_ID`, `TRAFFIC_ARCHIVE_GIST_ID`)
  - Guides through PAT secret setup
  - `--configure` updates dashboard, README, and workflow with project values
  - `--dry-run` and `--non-interactive` modes for safe testing
- JSONL session log toolkit in `tests/one-offs/thinking/`
  - `inspect_jsonl_schema.py` — schema exploration for CC transcripts
  - `search_session_log.py` — content search across JSONL logs
  - `extract_plan_from_jsonl.py` — recover overwritten plan files
- GitHub Issues: ghtraf CLI epic (#6), Star History views (#7), Token distribution (#8)
- One-off scripts from production debugging (tests/one-offs/): backfill,
  fix, verify, and merge-logic test scripts with pre-operation state snapshots

### Changed
- README badges: version, installs, views, clones, license (dog-fooded from own gists)
- Dashboard (`docs/stats/index.html`) configured for `djdarcy/github-traffic-tracker`
- Dashboard README (`docs/stats/README.md`) configured with project links
- Workflow (`traffic-badges.yml`) updated: `workflow_run` commented out, version 0.1.0
- Test fixtures cleaned: all triton/DazzleML references replaced with generic ExampleOrg values
- Fixed stale project name in `scripts/update-version.sh` comment

## [0.1.0-alpha] - 2026-02-26

Initial project scaffold — extracted from production use in [NCSI Resolver](https://github.com/DazzleTools/Windows-No-Internet-Secured-BUGFIX) (v0.7.12) and [comfyui-triton-sageattention-installer](https://github.com/DazzleML/comfyui-triton-and-sageattention-installer) (v0.8.3).

### Added
- Project structure with RepoKit hooks and versioning
- GitHub Issues: Roadmap (#1), Quick Notes (#2), Embeddable Charts (#3), Badge Collection (#4), Time-Segmented History (#5)
