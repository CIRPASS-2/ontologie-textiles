"""Exact 2.1.0 header transition from the approved cumulative candidate."""
from functools import lru_cache
from pathlib import Path
import re
import subprocess
from rdflib import Graph
from rdflib.compare import isomorphic

ROOT = Path(__file__).resolve().parents[1]
BASELINE = 'bd4f84d202ea34249f9a2489430a15751e0de3f1'
VERSION = '2.1.0'
DATE = '2026-12-04'
OLD = 'integration-2026-11.3'


@lru_cache(maxsize=None)
def baseline_bytes(path):
    return subprocess.check_output(['git', 'show', BASELINE + ':' + path], cwd=ROOT)


def expected_bytes(raw, path):
    """Change enumerated ontology-header fields; preserve all other source bytes."""
    iri = 'https://w3id.org/eudpp/' + Path(path).stem
    text = raw.decode('utf8')
    if path.startswith('compat/'):
        text = text.replace(iri + '/dev/' + OLD, iri + '/' + VERSION)
        text = text.replace(iri + '/dev/integration-2026-11.2', iri + '/2.0.0')
        text = text.replace('"Version ' + OLD + '"', '"Version ' + VERSION + '"')
    else:
        text = text.replace('owl:versionIRI <' + iri + '/dev/' + OLD + '>',
                            'owl:versionIRI <' + iri + '/' + VERSION + '>')
        text = text.replace('owl:versionInfo "Version ' + OLD + '"',
                            'owl:versionInfo "Version ' + VERSION + '"')
        if path == 'ontology/textile-common.ttl':
            text = text.replace('    owl:priorVersion <' + iri + '/dev/integration-2026-11.2> ;\n', '')
        else:
            text = text.replace('owl:priorVersion <' + iri + '/dev/integration-2026-11.2>',
                                'owl:priorVersion <' + iri + '/2.0.0>')
        text = text.replace('Version ' + OLD + '."@en', 'Version ' + VERSION + '."@en')
        text, count = re.subn(r'(    dcterms:modified ")[^"]+("\^\^xsd:date)',
                              lambda m: m[1] + DATE + m[2], text)
        if count != 1:
            raise ValueError('Expected one revision date: ' + path)
    return text.encode('utf8')


def preserved_bytes(raw, path):
    """Compose historical byte guards with only the approved later transitions."""
    if path.startswith(('ontology/textile-', 'compat/')):
        return expected_bytes(raw, path)
    if path == 'shacl/README.md':
        raw = raw.replace(b'the issue #20 source implementation records describe test-only guards for', b'the regression fixtures contain test-only guards for')
        raw = raw.replace(b'[cumulative integration record](../migration/PHASE4_IMPLEMENTATION.md)', b'[reproduction guidance](../migration/README.md#reproduction)')
        raw = raw.replace(b'[point-5](../docs/ISSUE20_POINT5_IMPLEMENTATION.md)', b'[outcome guidance](../docs/MODELLING_GUIDE.md#txt-dec-015)')
        raw = raw.replace(b'[point-6](../docs/ISSUE20_POINT6_IMPLEMENTATION.md) source records', b'[timing guidance](../docs/MODELLING_GUIDE.md#assessment-times)')
    if path == 'examples/README.md':
        raw = raw.replace(
            b'reference-individual dataset for the unpublished `integration-2026-11.3`\npackage. They',
            b'reference-individual dataset for Textile Ontology 2.1.0.\nThey')
    if path == 'tests/test_migration_publication.py':
        raw = raw.replace(b"'integration-2026-11.3' in landing", b"'2.1.0' in landing")
    return raw


def expected_catalogue(raw):
    # Validation profiles have independent, byte-preserved version identities.
    pattern = rb'(name="https://w3id.org/eudpp/textile-[a-z-]+)/dev/integration-2026-11\.3(")'
    return re.sub(pattern, lambda m:m[1]+b'/2.1.0'+m[2], raw)


def expected_public_loader(raw):
    old = b"URIRef(str(ontology)+'/dev/integration-2026-11.3')"
    new = b"URIRef(str(ontology)+'/2.1.0')"
    if raw.count(old) != 1:
        raise ValueError('Public version assertion precondition changed')
    return raw.replace(old, new).replace(b'Current Textile development version mismatch',
                                        b'Current Textile release version mismatch').replace(
        b'Current Textile modules use the approved unpublished development identity.',
        b'Current Textile modules use the approved 2.1.0 release identity.')


def expected_graph(graph, path):
    from migration.integration_contract import _parse_source_turtle as parse_turtle
    original = parse_turtle(baseline_bytes(path).decode('utf8'), path)
    if not isomorphic(graph, original):
        raise ValueError('Release precondition differs from cumulative baseline: ' + path)
    return parse_turtle(expected_bytes(baseline_bytes(path), path).decode('utf8'), path)


def restore_graph(graph, path):
    from migration.integration_contract import _parse_source_turtle as parse_turtle
    original = parse_turtle(baseline_bytes(path).decode('utf8'), path)
    if not isomorphic(graph, expected_graph(original, path)):
        raise ValueError('Unauthorized release graph: ' + path)
    return original


def prepare():
    paths = sorted('ontology/' + p.name for p in (ROOT/'ontology').glob('textile-*.ttl'))
    paths.append('compat/textile-connector.ttl')
    for path in paths:
        (ROOT/path).write_bytes(expected_bytes(baseline_bytes(path), path))
    (ROOT/'VERSION').write_text(VERSION + '\n', encoding='utf8', newline='\n')
    (ROOT/'catalog-v001.xml').write_bytes(expected_catalogue(baseline_bytes('catalog-v001.xml')))
    (ROOT/'scripts/validate_public.py').write_bytes(expected_public_loader(baseline_bytes('scripts/validate_public.py')))


if __name__ == '__main__':
    prepare()
