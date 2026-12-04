"""Build the derived twelve-module consultation graph, without external expansion."""
import hashlib
import json
from pathlib import Path
from rdflib import Graph, Literal, URIRef, RDF, RDFS, OWL
from rdflib.namespace import DCTERMS
from rdflib.compare import to_canonical_graph

ROOT = Path(__file__).resolve().parents[1]
MODULES = ('core', 'common', 'structure', 'durability', 'assessment', 'indicator',
           'associated-materials', 'process', 'context', 'repairability',
           'recyclability', 'soc')
OUTPUT = 'docs/derived/textile-ontology-complete.ttl'


def build(root=ROOT):
    root = Path(root)
    header = Graph().parse(root/'ontology/textile-ontology.ttl')
    ontology = URIRef('https://w3id.org/eudpp/textile-ontology')
    result = Graph()
    for prefix, namespace in header.namespaces():
        result.bind(prefix, namespace)
    for triple in header:
        if triple[1] != OWL.imports:
            result.add(triple)
    result.set((ontology, DCTERMS.title, Literal('CIRPASS Textile Ontology — complete reference', lang='en')))
    result.set((ontology, DCTERMS.description, Literal(
        'Derived consultation representation of the twelve Textile modules. Original term IRIs, '
        'module ownership and term axioms are preserved. External dependencies remain imports; '
        'their full ontologies are not inlined. The canonical modular entry point remains separate.', lang='en')))
    inventory = []
    modules = {URIRef('https://w3id.org/eudpp/textile-' + module) for module in MODULES}
    for module in MODULES:
        path = 'ontology/textile-' + module + '.ttl'
        graph = Graph().parse(root/path)
        owner = URIRef('https://w3id.org/eudpp/textile-' + module)
        if set(graph.subjects(RDF.type, OWL.Ontology)) != {owner}:
            raise ValueError('Unexpected source ontology header: ' + path)
        for prefix, namespace in graph.namespaces():
            result.bind(prefix, namespace)
        for triple in graph:
            if triple[0] != owner:
                result.add(triple)
        for imported in graph.objects(owner, OWL.imports):
            if imported not in modules:
                result.add((ontology, OWL.imports, imported))
        result.add((ontology, DCTERMS.source, graph.value(owner, OWL.versionIRI)))
        inventory.append(dict(module=module, source=path,
                              sha256=hashlib.sha256((root/path).read_bytes()).hexdigest(),
                              defined_resources=len(set(graph.subjects(RDFS.isDefinedBy, owner)))))
    prefixes = ''.join('@prefix ' + prefix + ': <' + str(namespace) + '> .\n'
                       for prefix, namespace in sorted(result.namespaces()))
    data = prefixes + '\n' + ''.join(' '.join(t.n3() for t in row) + ' .\n'
        for row in sorted(to_canonical_graph(result), key=lambda row: tuple(t.n3() for t in row)))
    scope = dict(release=(root/'VERSION').read_text('utf8').strip(),
                 representation='Derived consultation view; not a new ontology module',
                 module_headers='One existing network header; module headers remain in canonical source files',
                 dependencies='Only external imports from the twelve module headers; no external closure expansion',
                 sources=inventory, defined_resources=sum(x['defined_resources'] for x in inventory),
                 imported_ontologies=sorted(map(str, result.objects(ontology, OWL.imports))),
                 triples=len(result), sha256=hashlib.sha256(data.encode('utf8')).hexdigest())
    return data.encode('utf8'), scope


def main():
    raw, scope = build()
    output = ROOT/OUTPUT
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(raw)
    (output.parent/'textile-complete-sources.json').write_text(
        json.dumps(scope, indent=2) + '\n', encoding='utf8', newline='\n')
    print('Complete consultation graph:', scope['defined_resources'], 'defined resources;', scope['triples'], 'triples')


if __name__ == '__main__':
    main()
