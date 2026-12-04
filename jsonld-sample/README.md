# Compact JSON-LD with the OSLO context

What the OSLO counts look like as **compact JSON-LD**: the field names of the
OSLO implementation model Verkeersmetingen, not full IRIs. This is a sample for
point M25 of the API review ("What 'JSON-LD' means here").

## Files

| File | What |
|---|---|
| `tlc.ttl` | Input: live TLC, traverse ARL_103, 13/03/2026 12:58–13:00 (2 counts, 2 speeds) |
| `tlc.jsonld` | The same, as compact JSON-LD |
| `bike_devices.ttl` | Input: one measure location (bike counter CEK049) with its road segment |
| `bike_devices.jsonld` | The same, as compact JSON-LD |
| `compact.py` | The conversion: RDF in, compact JSON-LD out |

Each `.jsonld` holds exactly the same triples as its `.ttl` (checked with
`rdflib.compare.isomorphic`). Only the notation differs.

## The context

```json
"@context": [
  "https://implementatie.data.vlaanderen.be/doc/implementatiemodel/verkeersmetingen/context/Verkeersmetingen-im.jsonld",
  { "impl": "https://implementatie.data.vlaanderen.be/ns/vsds-verkeersmetingen#", "time": "http://www.w3.org/2006/time#", ... }
]
```

- **First entry:** the context OSLO publishes for the implementation model
  Verkeersmetingen, the model of the `vsds-verkeersmetingen` namespace used by
  the mappings. It is used unchanged, so every field name is the one OSLO
  defines (`Verkeerstelling.verkeerstellingTellingresultaat`,
  `Verkeersmeting.geobserveerdObject`, ...).
- **Second entry:** only prefixes, for namespaces the OSLO context has no terms
  for. It renames nothing. Properties without an OSLO term stay as prefixed IRIs
  (`time:hasBeginning`). Do not invent short names for them: a consumer then
  needs your context, not OSLO's, to read the data.
- The application profile page links its own context
  (`https://data.vlaanderen.be/html/verkeersmetingen-ap.jsonld`), but that link
  returns 404, and the profile does not use the `vsds-verkeersmetingen` terms.

## Example: one count

```json
{
  "@id": "http://example.org/id/measurement/ARL_103-tlc-aantal-20260313T115800Z",
  "@type": ["Verkeersmeting", "Verkeerstelling"],
  "om:OM_Observation.phenomenonTime": {
    "@type": "time:TemporalEntity",
    "time:hasBeginning": { "@type": "time:Instant",
      "time:inXSDDateTimeStamp": { "@type": "xsd:dateTimeStamp", "@value": "2026-03-13T12:58:00+01:00" } },
    "time:hasEnd": { "@type": "time:Instant",
      "time:inXSDDateTimeStamp": { "@type": "xsd:dateTimeStamp", "@value": "2026-03-13T12:59:00+01:00" } }
  },
  "Verkeersmeting.uitgevoerdMet": { "@type": "Sensor", "dcterms:type": { "@id": "meetinstrumenttype:standaard_Camera" } },
  "Verkeersmeting.geobserveerdObject": "http://example.org/id/measureLocation/ARL_103",
  "Verkeerstelling.verkeerstellingGeobserveerdKenmerk": {
    "@type": "Verkeerstellingkenmerk",
    "Verkeerskenmerk.voertuigType": ["voertuigtype:auto"],
    "Verkeerstellingkenmerk.kenmerktype": "kenmerktype:aantal",
    "impl:Verkeerstellingkenmerk.meetrichting": { "@id": "linkdirection:inOppositeDirection" }
  },
  "Verkeerstelling.verkeerstellingTellingresultaat": 8.0
}
```

(The `example.org` identifiers are the placeholders of point M24.)

## Fields that stay prefixed

These properties and classes have no term in the OSLO context, or OSLO's term
points to a different IRI than the one in the data:

| In the data | Why it is not an OSLO term |
|---|---|
| `om:OM_Observation.phenomenonTime` | The context's `Verkeersmeting.fenomeenTijd` uses `https://def.isotc211.org/...`. The data, and the Gader queries that read it, use `http://def.isotc211.org/...`. Keep `http`. |
| `om:OM_Observation.result` (speed) | The context's `Verkeerssnelheidsmeting.resultaat` is `OM_Measurement.result`. To check against the model; not changed here. |
| `impl:Verkeerstellingkenmerk.meetrichting`, `impl:Verkeerssnelheidsmetingkenmerk.meetrichting` | Missing in OSLO: the implementation model has no meetrichting yet. It belongs on the kenmerk of the measurement and gives the direction that measurement was taken in. `weg:rijrichting` on the location says which directions are measured there: a location can be `bothDirections` while its measurements are `inDirection` and `inOppositeDirection`. Kept as is until OSLO adds the term. |
| `time:hasBeginning`, `time:hasEnd`, `time:inXSDDateTimeStamp` | OSLO has no terms for the W3C Time ontology; its `TemporeleEntiteit` is a placeholder (`http://fixme.com#...`). |
| `schema:value`, `schema:unitCode` | No terms in the context. |
| `dcterms:type` (sensor type) | No term for it. |
| `netwerk:Knoop`, `sf:LineString` | The context has `Wegknoop` (`weg:Wegknoop`) and `Lijnstring` (another LineString IRI). |

## How to produce it

```bash
pip install rdflib pyld
python compact.py tlc.ttl -o tlc.jsonld
python compact.py bike_devices.ttl --type Verkeersmeetpunt -o bike_devices.jsonld
```

`compact.py` has one function, `to_compact_jsonld(rdf_text, rdf_format, root_type)`:

1. rdflib reads the RDF and writes it as expanded JSON-LD, with no context;
2. pyld **frames** it with the context, so each measurement or location becomes
   one object with its blank nodes (time, sensor, kenmerk, result) nested inside.
   rdflib's own `context=` option gives the same field names, but it leaves
   every blank node as a separate object at the top level.

`--type` chooses the top-level objects: `Verkeersmeting` for measurements,
`Verkeersmeetpunt` for traverses and other measure locations.

## Using it in the API

- **One function for all output:** call the same function from the API
  answers and from the monthly zips, so both stay equal.
- **Context:** pin the OSLO context URL as above. pyld fetches it once per
  process. Load it from a local copy if the server must not fetch it.
- **Media types:** offer the other serialisations next to it:
  `application/ld+json` (this compact form), `text/turtle`,
  `application/n-triples` and `application/rdf+xml`.
- **Cache key:** if answers are cached, put the format in the key.

Tested with Python 3.12 (rdflib 7.6, pyld 3.3) and the published context of
04/12/2026. `compact.py` also compiles on Python 3.8, but was not run there.
