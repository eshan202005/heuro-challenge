# Ontology and graph meanings

An ontology defines what kinds of things exist and what relationships mean. The knowledge graph fills those definitions with the actual database records.

| Relationship | Meaning in this project |
| --- | --- |
| Parcel owned_by Owner | Current holder entry in the source; ownership edge properties include the recorded fraction and area share. |
| located_in | Administrative containment: Parcel -> Village -> Tehsil -> District -> State. |
| Parcel near Infrastructure | Source mapped feature <= 5000 m from an estimated official-envelope midpoint, within captured coverage. Straight-line projected distance; not exact boundary or road travel. |
| Parcel has_climate_observation ClimateObservation | An observation requested at the assignment village reference coordinate, linked for this study. |
| ClimateObservation sampled_at Location | Actual coordinate used in the NASA request. |
| Parcel reference_location Location | Estimated point calculated from the official plot bounds. |
| Parcel observed_in SatelliteImage | Reference browse image covering that estimated point; not proof of exact scalar parcel NDVI. |
| derived_from Source | The evidence used for an entity or assertion. |

Infrastructure subclasses are Road, RailwayLine, RailwayStation, Canal, and Waterway. AdministrativeArea subclasses are Village, Tehsil, District, and State. Khasra is stored as a scalar label scoped by village; introducing a separate Khasra class is unnecessary for this small dataset.

The design permits several owners for a parcel and several observations on different dates. Person names alone are not identities. Exact polygon and scalar NDVI absence is represented as missing data, not a false value.

ontology.ttl is an OWL/RDFS definition. knowledge_graph.ttl is the populated RDF export. Assertions are reified so source and context remain attached to relationships. knowledge_graph.json is the same project's node/edge representation, and PostgreSQL graph_nodes/graph_edges retain queryable relational copies.

ontology_diagram.png/.svg show allowed types and relations. outputs/graph_overview.png/.svg show selected actual entities; holder row labels map to the generated answer table. Full source nodes and all included nearby mapped features are in the complete exports.

The local example.org namespace is an identifier convention for this project, not a claim of a hosted service.
