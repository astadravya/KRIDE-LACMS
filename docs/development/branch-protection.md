# Branch protection for `main` (one-time setup by the repository owner)

Goal: nothing reaches `main` unless CI is green and the owner approved it.
These steps need owner access on GitHub; they cannot be done from code.

> Branch protection on **private** repositories needs a paid GitHub plan
> (Pro, Team or Enterprise). On GitHub Free, the rules below are shown but not
> enforced for private repos. If the account stays on Free, CI still runs and
> reports failures on every PR, but merging a red PR is only prevented by
> discipline. Upgrading to GitHub Pro enables enforcement.

## Steps (ruleset, recommended)

1. Open **Settings → Rules → Rulesets → New ruleset → New branch ruleset**.
2. Name: `protect-main`. Enforcement status: **Active**.
3. Target branches: **Add target → Include default branch**.
4. Turn on:
   - **Restrict deletions**
   - **Block force pushes**
   - **Require linear history**
   - **Require a pull request before merging**
     - Required approvals: **1** (use 0 while you are the only contributor,
       because GitHub does not let authors approve their own PRs)
     - **Dismiss stale pull request approvals when new commits are pushed**
     - **Require review from Code Owners**
     - **Require conversation resolution before merging**
   - **Require status checks to pass**
     - **Require branches to be up to date before merging**
     - Add these checks (they appear after CI has run once on a PR):
       - `Client data guard`
       - `Lint and type check`
       - `Tests (coverage >= 90%)`
       - `Security scan`
5. Bypass list: leave empty, so the rules apply to admins too.
6. **Create**.

## Also recommended

- **Settings → General → Pull Requests**: allow **squash merging** only, and
  tick **Automatically delete head branches**.
- **Settings → Code security**: enable **Dependabot alerts**, **Dependabot
  security updates** and **Secret scanning / push protection** (available on
  private repos depending on plan).
- **Settings → Actions → General**: Workflow permissions **Read repository
  contents** (the default for new repos).

## What each required check blocks

| Check | Fails when |
|---|---|
| Client data guard | A spreadsheet, office document, PDF, CSV or dump is tracked outside `tests/fixtures/synthetic/` |
| Lint and type check | Ruff finds a lint or formatting issue, or strict mypy finds a type error |
| Tests (coverage >= 90%) | Any test fails, any warning is raised, or coverage drops below 90% |
| Security scan | Bandit flags insecure code, or pip-audit finds a known-vulnerable dependency |
