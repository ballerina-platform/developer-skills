# GitHub mechanics

## Defaults (from the HTTP spec-gap campaign)

- Epic: `wso2/product-integrator`, labels `Type/Epic`, `Area/Ballerina`.
- Section issues and leaf issues: `ballerina-platform/ballerina-library`.
  - Section issue labels: `Type/Task`, `module/<name>`.
  - Bug leaf labels: `Type/Bug`, `module/<name>`, `Priority/High|Medium|Low`.
  - Other leaf labels (spec updates, missing tests, minor gaps, untested MUST): `Type/Task`, `module/<name>`. No team label on `ballerina-platform` issues.
- Section and leaf titles carry no package prefix; the `module/<name>` and `Area/*` labels identify the package and area. The epic title is `[Ballerina][<library name>] Spec conformance gaps (<date>)` because it lives in a shared repository.

These are conventions of one team; confirm them with the user and adjust. Labels must already exist in the target repo (`gh api repos/<repo>/labels --paginate --jq '.[].name'`). The script checks and stops on missing labels.

## Linking

Sub-issues use GitHub's native sub-issue API, which works across repositories:

```sh
# create (the response contains "number" and "id")
gh api repos/<owner>/<repo>/issues --method POST --input payload.json
# link: sub_issue_id is the child's numeric "id", not its number, and must be a JSON integer
gh api repos/<parent-owner>/<parent-repo>/issues/<parent-number>/sub_issues --method POST --input - <<< '{"sub_issue_id": 123456}'
# inspect
gh api repos/<owner>/<repo>/issues/<number>/sub_issues
```

The parents also carry a task list (`<!-- sub-issues -->` block) so the tree is visible where the sub-issue panel is not.

## Limits

- Secondary rate limits apply to bursts of creates; the script waits `--delay` seconds (default 1) between writes. For 100+ issues raise it to 2 to 3.
- A parent can have at most 100 sub-issues. A section issue with more than 100 leaves must be split; tell the user and stop.
- Issues are public in public repos and may be cached or indexed even if deleted: this is why security findings are never filed.
