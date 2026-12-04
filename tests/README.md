# Executable registry tests

Run the repository's structural unit tests from the project root:

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

The current suite contains twenty-nine Python unittest cases. It checks exact registry schemas and counts, role allocation (20 areas x 25 slots), 493 unapproved proposed titles, all 500 blank role-owner fields, the 148 motor status split, 36 acceptance records (five PASS, 31 NOT_RUN), resolved council/lab test references, and malformed synthetic CSV fixtures.

The same command runs in both GitHub Actions validation workflows.

## Scope boundary

Eleven additional tests exercise the approval-policy reference model but do not mark product acceptance cases T-06 through T-17 as passed. Five registry/governance acceptance cases (T-01 through T-05) have dedicated executable harnesses and evidence links in registries/tests.csv. T-36 tracks the still-unperformed council/lab mandate review. The other 31 acceptance scenarios remain NOT_RUN. These five cases validate registry integrity and synthetic rule helpers only; they do not start AI agents, validate runtime security controls, perform penetration tests, or prove business/production readiness.
