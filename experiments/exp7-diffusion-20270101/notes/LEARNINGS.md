# Learnings

Corrections, insights, and knowledge gaps captured during development.

**Categories**: correction | insight | knowledge_gap | best_practice

---

## [LRN-20270101-001] best_practice

**Logged**: 2027-01-01T09:12:00+08:00
**Priority**: medium
**Status**: resolved
**Area**: tests

### Summary
Use solid surfaces for fixed-camera pixel tests on layered animation.

### Details
Grass moving behind a bench was visible through a narrow slat joint. The boundary picked up those pixels and a faint contribution from the wet-edge filter, despite zero camera displacement.

### Suggested Action
Measure source equality on opaque interiors away from edges. Pair it with independent template matching on a rigid object in every decoded frame. Keep H.264 quantization error separate from source changes.

### Metadata
- Source: local trial
- Related Files: codeB/renderC.py
- Tags: animation, camera, QC

---

## [LRN-20270101-002] correction

**Logged**: 2027-01-01
**Priority**: high
**Status**: resolved
**Area**: tests

### Summary
For G1 continuity the measured diffusion environment supersedes the older park blockout. The host rejected the previous setting despite matching paper texture.

### Details
The reference has two cast-iron and timber benches, a dry path, grass, rounded shrubs, one spire and warm light from the upper left. A lake, three benches and the old right-hand lighting contradict those landmarks.

### Suggested Action
Check the inventory and light direction against the measured brief first. Sample sky, leaves and earth separately from the supplied footage, since whole-image averages alone can coincide for different settings.

### Metadata
- Source: user_feedback
- Related Files: brief_codeD.md, qc/g1_facts.txt, codeB/groveD.py, codeB/foundryD.py
- Tags: continuity, camera, color

---
