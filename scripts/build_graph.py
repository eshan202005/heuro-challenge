# BEGINNER READING NOTES
# Defines ontology classes/relationships explicitly. Reads actual database rows; makes entity
# nodes, relationship edges, source/context links; stores graph tables and exports
# JSON/Turtle.
# A def names reusable instructions; for repeats; if chooses; return gives a result back.
# Follow this file as: input -> operation -> output. Lines starting with # do not run.

"""Create a real, source-linked graph from the loaded canonical database."""

import argparse
import json
from rdflib import Graph, Literal, Namespace, RDF, RDFS, OWL, XSD

from database import connect, insert_rows, query
from project import ROOT, NEAR_METRES, PARCEL_ID, dump_json, load_json, json_default

EX = Namespace("https://example.org/heuro/")
CLASSES = {"Parcel": None, "Owner": None, "AdministrativeArea": None,
    "State": "AdministrativeArea", "District": "AdministrativeArea", "Tehsil": "AdministrativeArea", "Village": "AdministrativeArea",
    "Location": None, "Infrastructure": None, "Road": "Infrastructure", "RailwayLine": "Infrastructure", "RailwayStation": "Infrastructure",
    "Canal": "Infrastructure", "Waterway": "Infrastructure", "ClimateObservation": None, "SatelliteImage": None, "Source": None}
RELATIONS = {
    "owned_by": ("Parcel", "Owner", "Recorded current holder; not a legal adjudication. Shares are edge properties."),
    "located_in": (None, "AdministrativeArea", "Recorded administrative containment: parcel/village/tehsil/district/state."),
    "near": ("Parcel", "Infrastructure", "Mapped feature within 5000 m of estimated official-envelope midpoint. Straight-line local projected distance, not boundary/travel distance."),
    "has_climate_observation": ("Parcel", "ClimateObservation", "Source series linked through the assignment village request coordinate; not measured inside the parcel."),
    "observed_in": ("Parcel", "SatelliteImage", "Reference browse image whose window contains the estimated parcel point; no exact parcel NDVI inferred."),
    "reference_location": ("Parcel", "Location", "Estimated point from official plot envelope; not an exact polygon or surveyed centroid."),
    "sampled_at": ("ClimateObservation", "Location", "Coordinate used in the NASA request."),
    "derived_from": (None, "Source", "Evidence source used for this entity or claim."),
}


# Easy explanation: Use our explicit class and relationship definitions to write the ontology
# Turtle file. This defines meanings rather than actual parcel facts.
def ontology():
    graph = Graph(); graph.bind("heuro", EX); graph.bind("owl", OWL)
    for name, parent in CLASSES.items():
        graph.add((EX[name], RDF.type, OWL.Class)); graph.add((EX[name], RDFS.label, Literal(name)))
        if parent: graph.add((EX[name], RDFS.subClassOf, EX[parent]))
    for name, (domain, range_name, meaning) in RELATIONS.items():
        graph.add((EX[name], RDF.type, OWL.ObjectProperty)); graph.add((EX[name], RDFS.comment, Literal(meaning)))
        if domain: graph.add((EX[name], RDFS.domain, EX[domain]))
        graph.add((EX[name], RDFS.range, EX[range_name]))
    for name, meaning in {"khasra_no": "Plot label scoped by village; a scalar identifier rather than a separate class here.",
        "khata_no": "Recorded account identifier; text preserves leading zeros.", "ndvi": "Exact scalar remains absent when only browse imagery exists.",
        "geometry_json": "Exact parcel polygon remains null if unavailable."}.items():
        graph.add((EX[name], RDF.type, OWL.DatatypeProperty)); graph.add((EX[name], RDFS.comment, Literal(meaning)))
    graph.serialize(ROOT / "ontology/ontology.ttl", format="turtle")


# Easy explanation: Read actual database records, create graph nodes/edges with sources, store
# them, and export JSON/Turtle plus ontology definitions.
def main(backend="postgres"):
    canonical = load_json(ROOT / "data/processed/canonical_data.json")
    nodes, edges = [], []
    with connect(backend) as connection:
        # Read actual loaded records. Explicit columns omit backend-only spatial columns.
        data = {table: query(connection, f"SELECT {','.join(rows[0])} FROM {table} ORDER BY {next(iter(rows[0]))}") for table, rows in canonical.items() if rows and table != "provenance"}

        # Easy explanation: Add one real thing to the graph, with its ID, type, readable label,
        # properties and evidence source.
        def node(node_id, node_type, label, record):
            nodes.append({"node_id": node_id, "node_type": node_type, "label": label,
                "properties_json": json.dumps(record, ensure_ascii=False, default=json_default), "source_id": record["source_id"]})

        # Easy explanation: Connect two existing graph things using a named relationship; keep
        # extra details such as share or distance and its evidence.
        def edge(source, relation, target, evidence, **properties):
            edges.append({"edge_id": f"EDGE_{len(edges)+1:05d}", "source_node": source, "relation": relation,
                "target_node": target, "properties_json": json.dumps(properties, ensure_ascii=False, default=json_default), "source_id": evidence})

        for r in data["sources"]:
            node(r["source_id"], "Source", r["source_name"], {**r, "source_id": r["source_id"]})
            if r["parent_source_id"]: edge(r["source_id"], "derived_from", r["parent_source_id"], r["source_id"])
        for table, kind, key in [("states", "State", "state_id"), ("districts", "District", "district_id"),
            ("tehsils", "Tehsil", "tehsil_id"), ("villages", "Village", "village_id")]:
            for r in data[table]:
                node(r[key], kind, r["name"], r)
                parent = next((r[k] for k in ["state_id", "district_id", "tehsil_id"] if k in r and k != key), None)
                if parent: edge(r[key], "located_in", parent, r["source_id"])
        for r in data["locations"]: node(r["location_id"], "Location", r["basis"], r)
        for r in data["parcels"]:
            node(r["parcel_id"], "Parcel", "Khasra " + r["khasra_no"], r)
            edge(r["parcel_id"], "located_in", r["village_id"], r["source_id"])
            edge(r["parcel_id"], "reference_location", r["reference_location_id"], r["source_id"], quality="estimated")
        for r in data["owners"]: node(r["owner_id"], "Owner", r["owner_name"], r)
        for r in data["ownership"]:
            edge(r["parcel_id"], "owned_by", r["owner_id"], r["source_id"], source_order=r["source_order"],
                 share=f"{r['share_numerator']}/{r['share_denominator']}", share_area_ha=r["share_area_ha"])
        types = {"road": "Road", "railway_line": "RailwayLine", "railway_station": "RailwayStation", "canal": "Canal", "waterway": "Waterway"}
        # All mapped assets remain in canonical tables. The graph includes those
        # within our explicitly documented near threshold, without inventing adjacency.
        for r in data["infrastructure"]:
            if r["distance_m"] <= NEAR_METRES:
                node(r["asset_id"], types[r["asset_type"]], r["name"], r)
                edge(PARCEL_ID, "near", r["asset_id"], r["source_id"], distance_m=r["distance_m"],
                     distance_basis=r["distance_basis"], reference_location_id=r["reference_location_id"])
        for r in data["climate_observations"]:
            node(r["observation_id"], "ClimateObservation", str(r["observation_date"]), r)
            edge(PARCEL_ID, "has_climate_observation", r["observation_id"], r["source_id"], scope=r["scope"])
            edge(r["observation_id"], "sampled_at", r["location_id"], r["source_id"])
        for r in data["satellite_images"]:
            node(r["image_id"], "SatelliteImage", r["layer"] + " " + str(r["observation_date"]), r)
            edge(PARCEL_ID, "observed_in", r["image_id"], r["source_id"], scope=r["scope"])
        for n in nodes:
            if n["node_type"] != "Source": edge(n["node_id"], "derived_from", n["source_id"], n["source_id"])
        connection.execute("DELETE FROM graph_edges"); connection.execute("DELETE FROM graph_nodes")
        insert_rows(connection, "graph_nodes", nodes); insert_rows(connection, "graph_edges", edges)

    # RDF/Turtle is a portable graph representation, independent of database software.
    graph = Graph(); graph.bind("heuro", EX)
    for n in nodes:
        graph.add((EX[n["node_id"]], RDF.type, EX[n["node_type"]])); graph.add((EX[n["node_id"]], RDFS.label, Literal(n["label"])))
        for key, value in json.loads(n["properties_json"]).items():
            if value is not None:
                graph.add((EX[n["node_id"]], EX[key], Literal(json.dumps(value, ensure_ascii=False) if isinstance(value, (list, dict)) else value)))
    for e in edges:
        subject, predicate, obj = EX[e["source_node"]], EX[e["relation"]], EX[e["target_node"]]
        graph.add((subject, predicate, obj))
        # Reify the statement so its source and approximate-distance context travel with it.
        statement = EX[e["edge_id"]]
        for pred, value in [(RDF.type, RDF.Statement), (RDF.subject, subject), (RDF.predicate, predicate), (RDF.object, obj), (EX.derived_from, EX[e["source_id"]])]:
            graph.add((statement, pred, value))
        graph.add((statement, EX.context, Literal(e["properties_json"])))
    graph.serialize(ROOT / "ontology/knowledge_graph.ttl", format="turtle")
    dump_json(ROOT / "ontology/knowledge_graph.json", {"nodes": nodes, "edges": edges, "near_threshold_m": NEAR_METRES})
    ontology()
    print(f"Graph from {backend}: {len(nodes)} nodes, {len(edges)} edges, {len(graph)} RDF triples")
    return {"nodes": len(nodes), "edges": len(edges), "triples": len(graph)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--backend", choices=["postgres", "sqlite"], default="postgres")
    main(parser.parse_args().backend)
