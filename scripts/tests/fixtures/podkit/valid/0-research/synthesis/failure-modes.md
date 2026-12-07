# Failure modes

## FM-001: Wrong purchase order matched
- description: The agent matches an invoice to the wrong purchase order.
- layer: V
- kind: agent
- claims: [CLM-002]
- severity: high
- control_guide: Matching rule in the ontology.
- control_sensor: Read-back of the posted record.
