"""Turn OSLO RDF into compact JSON-LD with the OSLO Verkeersmetingen context.

    python compact.py measurements.ttl -o measurements.jsonld
    python compact.py locations.ttl --type Verkeersmeetpunt -o locations.jsonld

The terms come from the published context of the OSLO implementation model
Verkeersmetingen (OSLO_CONTEXT), unchanged. LOCAL_CONTEXT only adds prefixes for
the namespaces that context does not cover; it renames nothing. Properties the
OSLO context has no term for therefore stay as prefixed IRIs (time:hasBeginning).

Steps: rdflib reads the RDF and writes it as expanded JSON-LD; pyld frames it
with the context, so every measurement is one object with its blank nodes
(time, sensor, kenmerk, result) nested inside it.

Requires: rdflib >= 6, pyld (pip install rdflib pyld).
"""
import argparse
import json
import sys

from pyld import jsonld
from rdflib import Graph

# The JSON-LD context of the OSLO implementation model Verkeersmetingen
# (namespace vsds-verkeersmetingen), linked from
# https://implementatie.data.vlaanderen.be/doc/implementatiemodel/verkeersmetingen/
OSLO_CONTEXT = ("https://implementatie.data.vlaanderen.be/doc/implementatiemodel/"
                "verkeersmetingen/context/Verkeersmetingen-im.jsonld")

# Prefixes only, for namespaces the OSLO context has no terms for.
LOCAL_CONTEXT = {
    "impl": "https://implementatie.data.vlaanderen.be/ns/vsds-verkeersmetingen#",
    "verkeer": "https://data.vlaanderen.be/ns/verkeersmetingen#",
    "om": "http://def.isotc211.org/iso19156/2011/Observation#",
    "uom": "http://def.isotc211.org/iso19103/2005/UnitsOfMeasure#",
    "time": "http://www.w3.org/2006/time#",
    "sosa": "http://www.w3.org/ns/sosa/",
    "dcterms": "http://purl.org/dc/terms/",
    "schema": "http://schema.org/",
    "cdt": "https://w3id.org/cdt/",
    "xsd": "http://www.w3.org/2001/XMLSchema#",
    "geo": "http://www.opengis.net/ont/geosparql#",
    "sf": "http://www.opengis.net/ont/sf#",
    "netwerk": "https://data.vlaanderen.be/ns/netwerk#",
    "linkdirection": "http://inspire.ec.europa.eu/codelist/LinkDirectionValue/",
    "kenmerktype": "https://data.vlaanderen.be/id/concept/VkmVerkeersKenmerkType/",
    "voertuigtype": "https://data.vlaanderen.be/id/concept/VkmVoertuigType/",
    "meetinstrumenttype": "https://data.vlaanderen.be/id/concept/VkmMeetInstrumentType/",
}

CONTEXT = [OSLO_CONTEXT, LOCAL_CONTEXT]


def to_compact_jsonld(rdf_text, rdf_format="turtle", root_type="Verkeersmeting"):
    """RDF text -> compact JSON-LD (dict) with one top-level object per root_type."""
    g = Graph()
    g.parse(data=rdf_text, format=rdf_format)
    expanded = json.loads(g.serialize(format="json-ld"))
    frame = {"@context": CONTEXT, "@type": root_type}
    return jsonld.frame(expanded, frame, {"omitGraph": False})


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("rdf", help="RDF file (Turtle, N-Triples, ...)")
    p.add_argument("--format", default="turtle", help="rdflib input format (default: turtle)")
    p.add_argument("--type", default="Verkeersmeting",
                   help="OSLO term of the top-level objects (default: Verkeersmeting)")
    p.add_argument("-o", "--output", help="output file (default: stdout)")
    a = p.parse_args()
    with open(a.rdf, encoding="utf-8") as f:
        doc = to_compact_jsonld(f.read(), a.format, a.type)
    text = json.dumps(doc, ensure_ascii=False, indent=2) + "\n"
    if a.output:
        with open(a.output, "w", encoding="utf-8") as f:
            f.write(text)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
