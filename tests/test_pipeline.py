# BEGINNER READING NOTES
# 14 meaningful checks: units, missing/zero, IDs, historical/current holders, raw hashes,
# share totals, unknowns, image coverage, provenance, graph links, PostGIS distances and RDF
# parsing.
# A def names reusable instructions; for repeats; if chooses; return gives a result back.
# Follow this file as: input -> operation -> output. Lines starting with # do not run.

"""Meaningful checks: units, missing values, source truth, graph links, and native distances."""

from fractions import Fraction
import json
import os
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from normalize import area_values, climate_value, parse_holders
from project import ROOT, clean_identifier, canonical_road_ref, load_json, sha256
from database import connect, query


# Easy explanation: Checks for small cleaning rules: conversions, missing values, identifiers
# and current-holder parsing.
class NormalizationRules(unittest.TestCase):
    # Easy explanation: Check that hectares and square metres agree. A failure identifies a
    # broken project expectation.
    def test_hectares_and_square_metres_agree(self):
        self.assertEqual(area_values("0.025000", "Hectare"), (0.025, 250.0))
        self.assertEqual(area_values("250", "m2"), (0.025, 250.0))

    # Easy explanation: Check that undocumented bigha is not guessed. A failure identifies a
    # broken project expectation.
    def test_undocumented_bigha_is_not_guessed(self):
        with self.assertRaises(ValueError): area_values("1", "bigha")

    # Easy explanation: Check that missing and real zero stay different. A failure identifies a
    # broken project expectation.
    def test_missing_and_real_zero_stay_different(self):
        self.assertIsNone(climate_value(-999.0, -999.0))
        self.assertEqual(climate_value(0, -999.0), 0.0)
        self.assertAlmostEqual(climate_value(3.6, -999.0, solar=True), 1.0)

    # Easy explanation: Check that identifiers keep zeros subdivisions and hindi digits. A
    # failure identifies a broken project expectation.
    def test_identifiers_keep_zeros_subdivisions_and_hindi_digits(self):
        self.assertEqual(clean_identifier("00732"), "00732")
        self.assertEqual(clean_identifier("७९८ / १"), "798/1")

    # Easy explanation: Check that highway reference formatting. A failure identifies a broken
    # project expectation.
    def test_highway_reference_formatting(self):
        self.assertEqual(canonical_road_ref("NH334"), "NH-334")
        self.assertEqual(canonical_road_ref(" NH 58 "), "NH-58")

    # Easy explanation: Check that historical orders are not current holders. A failure
    # identifies a broken project expectation.
    def test_historical_orders_are_not_current_holders(self):
        text = "Owner Details\n1 :- नाम : वर्तमान संरक्षक का नाम : संरक्षक निवास स्थान : ग्राम\nOrder Description\n2 :- नाम : पुराना संरक्षक का नाम : अन्य निवास स्थान : ग्राम"
        rows = parse_holders(text)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["name_original"], "वर्तमान")


# Easy explanation: Checks the generated tables, saved sources, graph links and native PostGIS
# distances against important project expectations.
class LoadedEvidence(unittest.TestCase):
    # Easy explanation: Load the selected test backend and canonical tables once for the
    # following evidence checks.
    @classmethod
    def setUpClass(cls):
        cls.backend = os.environ.get("HEURO_TEST_BACKEND", "postgres")
        cls.data = load_json(ROOT / "data/processed/canonical_data.json")

    # Easy explanation: Check that all original source fingerprints match. A failure identifies
    # a broken project expectation.
    def test_all_original_source_fingerprints_match(self):
        count = 0
        for receipt in (ROOT / "data/raw").rglob("*.metadata.json"):
            meta = load_json(receipt)
            if meta.get("file"):
                self.assertEqual(sha256(ROOT / meta["file"]), meta["sha256"]); count += 1
        self.assertGreaterEqual(count, 20)

    # Easy explanation: Check that shares total one and parcel area. A failure identifies a
    # broken project expectation.
    def test_shares_total_one_and_parcel_area(self):
        shares = self.data["ownership"]
        self.assertEqual(len(shares), 16)
        self.assertEqual(sum((Fraction(r["share_numerator"], r["share_denominator"]) for r in shares), Fraction()), Fraction(1))
        for row in shares:
            expected = 0.025 * row["share_numerator"] / row["share_denominator"]
            self.assertAlmostEqual(row["share_area_ha"], expected)
        self.assertAlmostEqual(sum(r["share_area_ha"] for r in shares), 0.025)

    # Easy explanation: Check that unknown polygon and ndvi are not fabricated. A failure
    # identifies a broken project expectation.
    def test_unknown_polygon_and_ndvi_are_not_fabricated(self):
        self.assertIsNone(self.data["parcels"][0]["geometry_json"])
        self.assertTrue(all(r["ndvi"] is None for r in self.data["satellite_images"]))
        self.assertEqual(self.data["locations"][0]["quality"], "estimated")

    # Easy explanation: Check that reference images cover the estimated point. A failure
    # identifies a broken project expectation.
    def test_reference_images_cover_the_estimated_point(self):
        from shapely.geometry import Point, shape
        location = self.data["locations"][0]
        point = Point(location["longitude"], location["latitude"])
        for row in self.data["satellite_images"]:
            self.assertTrue(shape(json.loads(row["coverage_json"])).covers(point))

    # Easy explanation: Check that every canonical field has provenance. A failure identifies a
    # broken project expectation.
    def test_every_canonical_field_has_provenance(self):
        known = {(p["entity_type"], p["entity_id"], p["field_name"]) for p in self.data["provenance"]}
        for table, rows in self.data.items():
            if table in {"sources", "provenance"}: continue
            for row in rows:
                identity = next(iter(row.values()))
                for key in row:
                    if key != "source_id": self.assertIn((table, str(identity), key), known)

    # Easy explanation: Check that database and graph have expected links. A failure identifies
    # a broken project expectation.
    def test_database_and_graph_have_expected_links(self):
        with connect(self.backend) as connection:
            self.assertEqual(query(connection, "SELECT count(*) AS n FROM owners")[0]["n"], 16)
            self.assertEqual(query(connection, "SELECT count(*) AS n FROM climate_observations")[0]["n"], 31)
            self.assertEqual(query(connection, "SELECT count(*) AS n FROM graph_edges WHERE relation='owned_by'")[0]["n"], 16)
            self.assertEqual(query(connection, "SELECT count(*) AS n FROM graph_edges e LEFT JOIN graph_nodes n ON n.node_id=e.target_node WHERE n.node_id IS NULL")[0]["n"], 0)

    # Easy explanation: Check that postgis independently recomputes projected distances. A
    # failure identifies a broken project expectation.
    def test_postgis_independently_recomputes_projected_distances(self):
        if self.backend != "postgres": self.skipTest("Native PostGIS check only")
        with connect("postgres") as connection:
            result = query(connection, """SELECT max(abs(i.distance_m-ST_Distance(ST_Transform(p.reference_geom,32644),ST_Transform(i.geom,32644)))) AS error
                FROM infrastructure i JOIN parcels p ON i.reference_location_id=p.reference_location_id""")[0]
            self.assertLess(float(result["error"]), 0.001)
            self.assertEqual(query(connection, "SELECT count(*) AS n FROM parcels WHERE geom IS NOT NULL")[0]["n"], 0)

    # Easy explanation: Check that turtle graph parses and has current ownership. A failure
    # identifies a broken project expectation.
    def test_turtle_graph_parses_and_has_current_ownership(self):
        from rdflib import Graph, Namespace
        g = Graph().parse(ROOT / "ontology/knowledge_graph.ttl", format="turtle")
        ex = Namespace("https://example.org/heuro/")
        self.assertEqual(len(list(g.objects(ex.P_118661_798, ex.owned_by))), 16)


if __name__ == "__main__":
    unittest.main(verbosity=2)
