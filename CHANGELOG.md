# Changelog

## integration-2026-11.2

Canonical Textile Common replaces the active Connector document, while a complete
generated Connector representation preserves all existing term IRIs. The approved
reference-duration SHACL profile and isolated catalogue routes are integrated.

## integration-2026-11.1 (unpublished)

Retain issue #9 clarifications and integrate the issue #12 fibre and packaging decisions.
The active catalogue uses separate development version IRIs.

## CORE MAT classification alignment - 2026-11-02

Addressed Nader Jelassi's source PR #19 review: FibreTypeConcept now subclasses
CORE MaterialType and hasFibreType specializes CORE hasMaterialType. These two
project-approved OWL bridges preserve SKOS classifications, structured
composition and product roles. No JRC-prescribed alignment is claimed.
Removed the obsolete local skos:closeMatch declaration from Textile Connector
and corrected the fibre-composition and PackagingMaterial modelling notes.
Candidate version identities, six creators, CORE/MIREOT inputs and historical
bytes remain unchanged. See the
[preservation and reproduction guidance](migration/README.md#reproduction).

## Final creator metadata update - 2026-10-27

Added Ivo Ladenius, Andreas Schneider, Jan Merckx and Piero de Sabbata as
creators on all 13 Textile ontology headers, preserving Elio Hbeich and
BOUGACHA Racem. Canonical graphs change only by those 52 creator triples.
Regenerated all twelve WIDOCO modules and the network landing page. The owner
also approved normalizing 27 previously inconsistent non-Turtle documentation
exports to their canonical sources; exact differences are recorded in
[creator export differences](migration/creator-export-differences.json). Candidate version and
semantic axioms are unchanged.

## 2.0.0 candidate — 2026-10-27

Breaking migration to owner-designated October 2026 CORE: bounded SOC/CON,
updated P_DPP/EVENT and structurally compatible ACTOR/MAT reuse. Retained Textile
threshold expressions, evaluations, reference bases, reporting levels, parts,
regulatory sources and instructions. IDENT remains deferred.

E10 is now `example-10-textile-soc-v2.0.0.ttl`. V08/I08 retain maximum/range
threshold behaviour and the original inverted-range defect. Strict SHACL result
matching, a separate complete-report profile and migration/inference controls
cover the changed contract. Historical 1.1.2/SoC MIREOT 1.1.3 bytes are preserved.
No creator changes or publication approval are included.

## Targeted independent audit corrections

Historical catalogue isolation; attribution for 42 copied SOC definitions;
inverse and non-textile component membership; evaluation ownership; complete
96-resource mapping inventory; explicit converter failures; metadata and E10
restoration; bounded CON fidelity; additional constraint regressions.
See [reproduction guidance](migration/README.md#reproduction).

## 1.1.2 historical baseline

Accepted baseline `1ca2aa89241785dedeab430247bc9947daf69881` is preserved with
its original changelog, manifest, catalogue, sources and generated documentation.

## Unpublished integration-2026-11.3

Integrate the five approved Assessment interoperability properties and the
separate temporal guidance, retaining Common and complete Connector compatibility.
The assessed-aspect profile remains optional and unversioned. This internal
identity is not a public release number.
