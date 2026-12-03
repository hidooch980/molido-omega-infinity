# Evidence record standard

Every material claim or decision receives an evidence record.

Required fields: evidence ID, decision/work item IDs, owner, reviewer and approver, repository/branch/commit/artifact digest, requirement and test IDs, environment, commands, inputs/outputs, sources and provenance, actual result and limitations, status, timestamp, retention class, dissent, exceptions and remediation, human approval reference.

Evidence levels: E0 assumption; E1 traceable source/observation; E2 checked method/result; E3 independent reproduction/audit.

Preserve original outputs. Do not edit test results to make them pass. Link corrections as new records. Redact secrets and personal/customer data from public evidence. Public repository content must not contain credentials, tokens, private keys or confidential customer data.
