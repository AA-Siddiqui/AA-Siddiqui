# Contribution chart updates

The `Update contribution chart` workflow refreshes `assets/contributions.svg` every day at 02:17 UTC (07:17 Asia/Karachi). It also runs when its workflow, generator, or tests change on `main`, and can be started from **Actions → Update contribution chart → Run workflow**.

The generator uses Python's standard library and GitHub GraphQL. No external chart service or Python packages are needed. The workflow commits only the contribution chart and only when its contents change.

## What the chart measures

The chart shows the most recent 365 calendar dates, through the current UTC time, using GitHub's contribution counts and visibility rules. Its subtitle shows the update date.

## Authentication

By default, the workflow uses the automatically supplied `GITHUB_TOKEN`; no additional secret is needed. Contribution visibility depends on what GitHub exposes to the token.

To include private contributions, add a repository Actions secret named `PROFILE_STATS_TOKEN` under **Settings → Secrets and variables → Actions**. A classic personal access token with `read:user` can read private contribution counts. Keep that token in the secret, never in source. The custom token is used only for reading statistics; checkout and push still use the repository's built-in token.

Only contribution counts and dates are published, not private repository names or contents.

## Checks and failures

Run:

```sh
python3 -m unittest discover -s tests -v
```

The generator retries transient API failures and validates the SVG before replacing the existing chart. API or rendering failures fail the workflow without committing changes. The existing chart remains available until the next successful run.

GitHub schedules can run later than the requested time. GitHub may disable scheduled workflows in public repositories after 60 days without repository activity; re-enable the workflow from the Actions tab if that happens.

References: [workflow schedules](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#onschedule), [GITHUB_TOKEN permissions](https://docs.github.com/en/actions/concepts/security/github_token), [contribution visibility](https://docs.github.com/en/graphql/reference/users#contributionscollection).
