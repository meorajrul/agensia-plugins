# Changelog

What changes for people who use the skills. Newest first.

## 2.3.0

**Added**
- One guide for each Pod type, with fixed headings, a filled example and a bad example.
- `podkit starter` creates the files for a Pod type.
- The Coordinator type, which routes to sub-Pods (PT008).
- Credits, a security policy and automatic tests.

**Changed: your checks may report more**
- P008 now runs on every platform. A write or irreversible tool must name a real `HC-###` checkpoint, an irreversible tool stays at HL2 or lower, and a Workflow may not target production.
- P002 skips a write only when `irreversible` and `consequential` are both `false`.
- PT007 warns when a type file differs from its template. The warning blocks `--strict`.
- A case passes only if all three runs pass. Earlier text also allowed a majority.
- The limit is seven capabilities for each Pod in every step. `spec-pod` used to say nine.

**Fixed: security**
- The handover page no longer runs script or loads images that are hidden in a document. Its two libraries are pinned.
- `podkit` refuses links that lead outside the project, and `handover --out` no longer overwrites project files.
- `diff` and `baseline --finalise` stop when a saved baseline no longer matches its receipt.

**Fixed: content**
- The invoice example had impossible test scores. The supplier example could change its answer when a weaker supplier was added.

**Upgrade:** run `podkit check <project> --scope all`, then fix or waive the new findings before you use `--strict`.

## 2.2.0

- Pod types, proposed access levels and the write relay pattern.

## 2.1.0

- Decision Pod detection and the decision SOP template.
