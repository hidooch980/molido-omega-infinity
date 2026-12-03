# Executable registry tests

Run the repository's structural unit tests from the project root:

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

The current suite contains thirteen Python unittest cases. It checks declared registry counts and CSV structure, verifies the 35 acceptance-test records are complete and have valid status values, and exercises synthetic malformed CSV fixtures (duplicate IDs, duplicate/blank headers, blank IDs, wrong row widths and wrong counts).

The same command runs in both GitHub Actions validation workflows.

## Scope boundary

These are repository-integrity tests only. They do not execute the 35 acceptance scenarios, start AI agents, validate security controls, perform penetration tests, or prove business/production readiness. All 35 acceptance scenarios remain NOT_RUN until their own fixtures, execution harnesses and evidence are implemented.
