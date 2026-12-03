# Executable registry tests

Run the repository's structural unit tests from the project root:

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

The current suite contains eighteen Python unittest cases. It checks exact registry schemas and counts, role allocation (20 areas x 25 slots), 493 unapproved proposed titles, all 500 blank role-owner fields, the 148 motor status split, 35 NOT_RUN acceptance records, unresolved X-02 references, and malformed synthetic CSV fixtures.

The same command runs in both GitHub Actions validation workflows.

## Scope boundary

Five registry/governance acceptance cases (T-01 through T-05) now have dedicated executable harnesses and evidence links in registries/tests.csv. The other 30 acceptance scenarios remain NOT_RUN. These five cases validate registry integrity and rule helpers only; they do not start AI agents, validate runtime security controls, perform penetration tests, or prove business/production readiness.
