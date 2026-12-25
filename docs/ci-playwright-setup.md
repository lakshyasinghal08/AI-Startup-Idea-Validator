# GitHub Actions Playwright CI Setup & Troubleshooting Guide

## 1. Root Cause of Prior CI Failure

The **Frontend CI** workflow (`.github/workflows/frontend.yml`) failed during browser installation with:

```text
BEWARE:
your OS is not officially supported by Playwright;
installing dependencies for ubuntu26.04-x64 as a fallback.

Error:
Playwright does not support chromium on ubuntu26.04-x64
```

### Why It Happened
- The workflow previously targeted `runs-on: ubuntu-latest`, which GitHub Actions moved to **Ubuntu 26.04 (`ubuntu26.04-x64`)**.
- `@playwright/test@1.51.1` only provides prebuilt browser binaries and verified OS dependency installers for **Ubuntu 22.04 LTS** and **Ubuntu 24.04 LTS**.

---

## 2. CI Configuration & Runner Fixes Implemented

### Supported Runner Pinning ([`.github/workflows/frontend.yml`](../.github/workflows/frontend.yml))
- Updated both `build` and `e2e-cross-browser` jobs from `runs-on: ubuntu-latest` to:
  ```yaml
  runs-on: ubuntu-22.04
  ```
- Retained `timeout-minutes: 10` (`build`) and `timeout-minutes: 15` (`e2e-cross-browser`) plus `actions/upload-artifact@v4` (`if: always()`) for `frontend/playwright-report/` and `frontend/test-results/`.

### Deterministic Playwright Installation & Diagnostic Logging
- Pinned `"@playwright/test": "1.51.1"` explicitly in [`frontend/package.json`](../frontend/package.json) (`devDependencies`) and synchronized `frontend/package-lock.json` so CI uses the standard clean installation flow:
  ```bash
  echo "OS: $(grep PRETTY_NAME /etc/os-release || uname -a)"
  echo "Node: $(node --version) | npm: $(npm --version)"
  npm ci
  VITE_API_BASE_URL=/api/v1 npm run build
  echo "Playwright version: $(npx --no playwright --version)"
  echo "Installing Playwright browsers..."
  npx --no playwright install --with-deps chromium firefox webkit
  echo "Running cross browser tests..."
  npx --no playwright test
  ```

---

## 3. Dependency Security Audit (`npm audit`) Analysis

Audited [`frontend/package.json`](../frontend/package.json) without running destructive major-version upgrades (`--force`):

| Package | Severity | Scope | Resolution Status |
| :--- | :---: | :--- | :--- |
| **`axios` (`1.0.0 – 1.21.1`)** | Moderate | Direct runtime dependency (`GHSA-26pv-57r2-4g6r`) | **Resolved cleanly** via non-breaking `npm audit fix` |
| **`playwright` & `@playwright/test` (`<1.55.1`)** | High (2 advisories) | `devDependencies` only (`GHSA-7mvr-c777-76hp`, browser installer SSL check; zero production bundle impact) | Intentionally kept at pinned `1.51.1` to preserve CI runner compatibility without `npm audit fix --force` (`1.66.1`) |

---

## 4. Troubleshooting Checklist

1. **Missing shared libraries (`libgtk`, `libnss3`, `libasound2`) on Linux:** Ensure `--with-deps` is passed to `npx --no playwright install --with-deps chromium firefox webkit` and the runner stays pinned to `ubuntu-22.04` (or `ubuntu-24.04`).
2. **Slow CI port startup on `vite preview`:** `frontend/playwright.config.mjs` sets `webServer.timeout: 60_000`, `workers: process.env.CI ? 1 : undefined`, `acceptDownloads: true`, and pipes server logs to CI output.
3. **External API network leaks during E2E:** CI builds with `VITE_API_BASE_URL=/api/v1`, keeping all mocked routes hermetic inside `page.route('**/api/v1/**')`.
4. **Inspecting flaky selectors or timeouts:** Download the `playwright-report` artifact uploaded cleanly on every CI run (including failures) and open `index.html` or trace zips.
