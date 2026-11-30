# Profile chart updates

The `Update profile charts` workflow refreshes `assets/contributions.svg` and `assets/languages.svg` every day at 02:17 UTC (07:17 Asia/Karachi). It also runs when its workflow, generator, or tests change on `main`, and can be started from **Actions → Update profile charts → Run workflow**.

The generator uses Python's standard library and GitHub GraphQL. No external chart service or Python packages are needed. The workflow commits only the two charts and only when their contents change.

## What the charts measure

- **Contributions:** the most recent 365 calendar dates, through the current UTC time, using GitHub's contribution counts and visibility rules.
- **Languages:** the six most common primary languages by number of owned repositories. Forks and archived repositories are included; repositories without a detected language contribute to the repository total but not to a language bar. This is not a count of code bytes or a measure of proficiency.
- Each chart shows its update date. Language totals show whether the source includes public repositories only or repositories accessible to a custom token.

## Authentication

By default, the workflow uses the automatically supplied `GITHUB_TOKEN`; no additional secret is needed. The language query explicitly requests public repositories in this mode. Contribution visibility depends on what GitHub exposes to the token.

To include private repository aggregates, add a repository Actions secret named `PROFILE_STATS_TOKEN` under **Settings → Secrets and variables → Actions**. A classic personal access token with `read:user` and `repo` can read private contributions and owned private-repository metadata. Keep that token in the secret, never in source. The custom token is used only for reading statistics; checkout and push still use the repository's built-in token.

Only aggregate counts and language names are published, not private repository names or contents. A custom token can see only the repositories it is authorized to access; the chart labels that scope as token-accessible.

## Checks and failures

Run:

```sh
python3 -m unittest discover -s tests -v
```

The generator retries transient API failures and fetches all repository pages. It validates both SVGs before replacing either existing chart. API or rendering failures fail the workflow without committing partial results. Existing charts remain available until the next successful run.

GitHub schedules can run later than the requested time. GitHub may disable scheduled workflows in public repositories after 60 days without repository activity; re-enable the workflow from the Actions tab if that happens.

References: [workflow schedules](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#onschedule), [GITHUB_TOKEN permissions](https://docs.github.com/en/actions/concepts/security/github_token), [contribution visibility](https://docs.github.com/en/graphql/reference/users#contributionscollection).
