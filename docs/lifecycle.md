# Delivery and release lifecycle

## Stages
1. LAB: isolated research and prototypes.
2. INTERNAL: team-only validation with synthetic or authorized data.
3. LIMITED PILOT: selected users and bounded scope.
4. PROGRESSIVE: gradual expansion with monitored rollback thresholds.
5. STABLE: production approval after all gates and human sign-off.

## Change workflow
Issue → owner and risk classification → design → threat model → implementation branch → automated tests → independent review → draft PR → human review → staged release authorization → monitoring → rollback or stabilization.

## Rollback requirements
Define trigger, last-known-good artifact, data migration reversibility, backup freshness, restore procedure, owner, recovery objective and validation. Test rollback before high-impact production changes.

No direct agent writes to protected production branches; no silent policy weakening; no unsigned update; no release based only on model-generated test summary.
