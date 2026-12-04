"""Release metadata, unchanged semantics and complete-reference correspondence."""
import io
import json
import subprocess
import tarfile
from pathlib import Path
import pytest
from rdflib import Graph, URIRef, Literal, RDF, OWL
from rdflib.compare import isomorphic
from rdflib.namespace import DCTERMS
from scripts import release_metadata as release
from scripts.build_textile_complete import MODULES, OUTPUT, build
from scripts.release_documents import verify_generated
from migration.public_records import verify_transition

ROOT = Path(__file__).resolve().parents[1]


def test_exact_release_headers_preserve_every_other_triple_and_source_byte():
    assert (ROOT/'VERSION').read_bytes() == b'2.1.0\n'
    for path in [*('ontology/' + p.name for p in (ROOT/'ontology').glob('textile-*.ttl')),
                 'compat/textile-connector.ttl']:
        old = release.baseline_bytes(path)
        assert (ROOT/path).read_bytes() == release.expected_bytes(old, path), path
        current = Graph().parse(ROOT/path)
        ontology = URIRef('https://w3id.org/eudpp/' + Path(path).stem)
        assert set(current.objects(ontology, OWL.versionIRI)) == {URIRef(str(ontology) + '/2.1.0')}
        assert set(current.objects(ontology, OWL.versionInfo)) == {Literal('Version 2.1.0')}
        if path == 'ontology/textile-common.ttl':
            assert not list(current.objects(ontology, OWL.priorVersion))
            assert (ontology, DCTERMS.replaces, URIRef('https://w3id.org/eudpp/textile-connector/2.0.0')) in current
        else:
            assert set(current.objects(ontology, OWL.priorVersion)) == {URIRef(str(ontology) + '/2.0.0')}
        restored = release.restore_graph(current, path)
        assert isomorphic(restored, Graph().parse(data=old, format='turtle'))
        allowed = {OWL.versionIRI, OWL.versionInfo, OWL.priorVersion,
                   DCTERMS.modified, DCTERMS.bibliographicCitation}
        current_body=Graph(); original_body=Graph()
        for triple in current:
            if triple[0] != ontology:current_body.add(triple)
        for triple in restored:
            if triple[0] != ontology:original_body.add(triple)
        assert isomorphic(current_body, original_body), path
        for s, p, o in {t for t in current if t[0]==ontology} ^ {t for t in restored if t[0]==ontology}:
            assert s == ontology and p in allowed, (path, s, p, o)
        assert set(current.objects(ontology, OWL.imports)) == set(restored.objects(ontology, OWL.imports))
    assert (ROOT/'catalog-v001.xml').read_bytes() == release.expected_catalogue(release.baseline_bytes('catalog-v001.xml'))


def test_release_restoration_rejects_an_unapproved_semantic_change():
    path = 'ontology/textile-durability.ttl'
    graph = Graph().parse(ROOT/path)
    graph.add((URIRef('urn:unexpected'), RDF.type, OWL.Class))
    with pytest.raises(ValueError, match='Unauthorized release graph'):
        release.restore_graph(graph, path)


def test_historical_scientific_example_shape_and_cleanup_inputs_are_preserved():
    areas = ('examples', 'shacl', 'dependencies', 'mireot', 'migration/core-sources',
             'migration/historical', 'migration/preservation-inputs', 'traceability',
             'docs/decisions')
    raw = subprocess.check_output(['git', 'archive', release.BASELINE, '--', *areas], cwd=ROOT)
    expected = set()
    with tarfile.open(fileobj=io.BytesIO(raw)) as archive:
        for member in archive:
            if member.isfile():
                expected.add(member.name)
                assert (ROOT/member.name).read_bytes() == archive.extractfile(member).read(), member.name
    current = {p.relative_to(ROOT).as_posix() for area in areas
               for p in (ROOT/area).rglob('*') if p.is_file()}
    assert current == expected
    verify_transition(ROOT)


def test_complete_reference_has_exact_scope_and_no_external_expansion():
    raw, scope = build(ROOT)
    assert len(MODULES) == len(set(MODULES)) == 12
    assert (ROOT/OUTPUT).read_bytes() == raw
    assert json.loads((ROOT/'docs/derived/textile-complete-sources.json').read_text('utf8')) == scope
    graph = Graph().parse(data=raw, format='turtle')
    assert set(graph.subjects(RDF.type, OWL.Ontology)) == {URIRef('https://w3id.org/eudpp/textile-ontology')}
    assert scope['defined_resources'] == 911
    assert len(scope['imported_ontologies']) == 7
    assert 'connector' not in {row['module'] for row in scope['sources']}
    expected_body=Graph()
    network=Graph().parse(ROOT/'ontology/textile-ontology.ttl')
    root_ontology=URIRef('https://w3id.org/eudpp/textile-ontology')
    for triple in network:
        if triple[0] != root_ontology and triple[1] != OWL.imports:expected_body.add(triple)
    for module in MODULES:
        source = Graph().parse(ROOT/f'ontology/textile-{module}.ttl')
        owner = URIRef('https://w3id.org/eudpp/textile-' + module)
        for triple in source:
            if triple[0] != owner:expected_body.add(triple)
    actual_body=Graph()
    for triple in graph:
        if triple[0] != root_ontology:actual_body.add(triple)
    assert isomorphic(expected_body,actual_body), 'Complete body differs from exact source union'


def test_all_generated_formats_navigation_webvowl_and_resource_coverage():
    report = verify_generated(ROOT)
    assert report['coverage']['complete'] == 911
    assert report['modules'] == 12 and report['graph_formats'] == 56
    landing = (ROOT/'docs/widoco/index.html').read_text('utf8')
    assert landing.count('<tr class="module-row">') == 12
    assert 'complete/index-en.html' in landing
    assert 'Legacy Connector compatibility' in landing


def test_release_presentation_and_independent_profile_identity():
    import re
    landing = (ROOT/'docs/widoco/index.html').read_text('utf8')
    assert landing.count('<p class="intro">') == 1
    assert not re.search(r'<p\b[^>]*>\s*<p\b', landing)
    complete = (ROOT/'docs/widoco/complete/index-en.html').read_text('utf8')
    assert 'Download serialization (derived twelve-module representation)' in complete
    assert 'canonical modules' in complete and 'remain authoritative' in complete
    for module in (*MODULES, 'connector', 'complete'):
        assert 'Ontology Specification Draft' in (ROOT/f'docs/widoco/{module}/index-en.html').read_text('utf8')
    profile = 'shacl/textile-quantitative-shapes.ttl'
    assert (ROOT/profile).read_bytes() == release.baseline_bytes(profile)
    graph = Graph().parse(ROOT/profile)
    identity = URIRef('https://w3id.org/eudpp/textile-shacl/quantitative/dev/integration-2026-11.3')
    assert set(graph.objects(None, OWL.versionIRI)) == {identity}
    from xml.etree import ElementTree as ET
    routes = {row.attrib['name']: row.attrib['uri'] for row in ET.parse(ROOT/'catalog-v001.xml').getroot()}
    assert routes[str(identity)] == profile
