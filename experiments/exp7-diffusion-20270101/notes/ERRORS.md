# Errors

Command failures and integration errors.

---
## [ERR-20261231-001] read_image
**Logged**: 2026-12-31T22:15:30.9933042+08:00
**Priority**: low
**Status**: resolved
**Area**: tests

### Summary
This runtime has no image input for direct preview.
### Error
read_image: model does not declare image input
### Context
Attempted to inspect local style references.
### Suggested Fix
Use numeric image checks and provide contact sheets for external viewing as briefed.
### Metadata
- Reproducible: yes
### Resolution
- **Resolved**: 2026-12-31T22:15:30.9933042+08:00
- **Notes**: Use decoded video metrics and layout checks; no model change.
---
## [ERR-20261231-002] grass outline
**Logged**: 2026-12-31T22:23:45.2482218+08:00
**Priority**: low
**Status**: resolved
**Area**: tests

### Summary
The final point of a grass blade was interpreted as another quadratic curve.
### Error
ValueError: not enough values to unpack (expected 4, got 2)
### Context
Background dry run with Cairo.
### Suggested Fix
Use explicit L after a Q when drawing a line segment.
### Metadata
- Reproducible: yes
- Related Files: codeB/park.py
### Resolution
- **Resolved**: 2026-12-31T22:23:45.2482218+08:00
- **Notes**: Corrected the path. Background render and tone sampling passed.
---
