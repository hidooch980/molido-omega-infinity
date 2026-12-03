# Executable registry tests

Run the repository's structural unit tests from the project root:

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

The current suite contains thirteen Python unittest cases. It checks exact registry schemas and counts, role allocation (20 areas x 25 slots), 493 unapproved proposed titles, all 500 blank role-owner fields, the 148 motor status split, 35 NOT_RUN acceptance records, unresolved X-02 references, and malformed synthetic CSV fixtures.

The same command runs in both GitHub Actions validation workflows.

## Scope boundary

These are repository-integrity tests only. They do not execute the 35 acceptance scenarios, start AI agents, validate security controls, perform penetration tests, or prove business/production readiness. All 35 acceptance scenarios remain NOT_RUN until their own fixtures, execution harnesses and evidence are implemented.
