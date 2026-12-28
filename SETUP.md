# Install Kin Ira's GitHub profile

## 1. Upload the package

1. Extract the ZIP on your computer.
2. Open https://github.com/k-kinairah/k-kinairah (your public profile repository).
3. Back up your existing README if desired. Upload the **contents** of the extracted folder, keeping the folder structure: README.md, assets/, scripts/, and .github/workflows/.
4. Commit to the default branch (usually main). In the web UI, use Add file → Upload files for the ordinary files; for the hidden workflow folder it may be easiest to use Add file → Create new file and type `.github/workflows/metrics.yml` as the filename, then paste that file's contents. Ensure scripts/update_analytics.py has also been uploaded in the scripts directory.
5. Refresh https://github.com/k-kinairah.

Alternatively, clone your existing repository with Git, copy the extracted files into it (including .github), review your changes, then run `git add README.md assets scripts .github/workflows/metrics.yml`, commit, and push. Keep existing unrelated files.

The SVGs are local to your repository. The header contains a typing animation, and the terminal has a softly blinking cursor. No fake screenshots are included; project graphics are abstract illustrations. All displayed artwork and link buttons are local SVGs; no image-generator services are needed.

## 2. Enable real analytics

1. Open the profile repository's **Actions** tab.
2. Select **Update profile analytics** → **Run workflow** → select the default branch → **Run workflow**.
3. If Actions are disabled, enable them first. The workflow requests repository contents write access, so it can commit the SVG. If the push fails, check your repository's Settings → Actions → General permissions and branch protection rules. Do not disable security rules just to run it; use a permitted branch/workflow route instead.
4. Once the run succeeds, reload your profile. The placeholder is replaced with the actual dashboard. It refreshes daily at 04:23 UTC (12:23 PM Philippine time, subject to GitHub scheduling delays). GitHub may disable scheduled workflows on inactive public repositories; manually rerun if needed.

### If GitHub rejects the contribution query

The default repository token is tried first unless an optional METRICS_TOKEN secret is present. GitHub may restrict token access to user contribution data. If the query fails, create an appropriately restricted personal access token for your own account that can read your contribution data. Add it via Settings → Secrets and variables → Actions → New repository secret named `METRICS_TOKEN`. Do not paste a token into README, source files, or chat. Review GitHub's token documentation before choosing permissions; avoid granting private repository access unless you explicitly want those counts published. Delete or rotate a token you no longer need. The optional secret is used **only for the GraphQL read**; the workflow's repository token is used for committing.

## 3. Understand the dashboard

- Contributions and active days: GitHub's contribution calendar for the returned period (typically the past year). The visible history depends on credential visibility and GitHub settings. If you choose a credential that can access private contribution counts, totals may include those counts; the public SVG will expose the aggregate totals/daily counts. It never displays private repository names.
- Public repositories: owned public repos returned by GitHub REST, including forks and the profile repository.
- Primary languages: the number of public, non-fork repositories assigned each primary language by GitHub; the four most frequent appear. Bar lengths are proportions of all such repositories with a reported language, not a measure of proficiency or lines of code.
- Calendar: colors reflect GitHub's provided relative contribution levels. No invented points.
- If an API request fails, the script exits without replacing the last valid card. The initial card contains no invented numbers.
- Verify the portfolio, LinkedIn links, skills, and project details before committing.

## 4. Personalize further

Add real project screenshots later only after selecting actual images from your projects. Keep their data and credentials sanitized. Local SVG illustrations can remain as the project headers.

The workflow has not been run in your authenticated GitHub repository by the package creator; the first run is the live integration check.
