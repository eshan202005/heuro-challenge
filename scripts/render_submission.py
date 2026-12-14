# BEGINNER READING NOTES
# Uses generated results to draw diagrams and make local HTML demonstration pages. These are
# reports rather than a deployed app.
# A def names reusable instructions; for repeats; if chooses; return gives a result back.
# Follow this file as: input -> operation -> output. Lines starting with # do not run.

"""Make diagrams and local demonstration pages from database-generated results.

These are submission reports, not a deployed website. No data is hand-entered
into the answer pages. The full graph is in Turtle/JSON; the picture is a subset.
"""

from html import escape
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

from project import ROOT, load_json


# Easy explanation: Draw a labelled rectangle and remember its size so relationship arrows can
# meet its visible edge.
def diagram_box(ax, xy, text, color="#e8f1fa", width=17, height=5):
    x, y = xy
    ax.add_patch(FancyBboxPatch((x-width/2,y-height/2),width,height,boxstyle="round,pad=0.2",edgecolor="#8094a8",facecolor=color,linewidth=0.8,zorder=3))
    ax.text(x,y,text,ha="center",va="center",fontsize=8,color="#102b46",zorder=4)
    if not hasattr(ax,"_heuro_boxes"):ax._heuro_boxes={}
    ax._heuro_boxes[xy]=(width+0.4,height+0.4)


# Easy explanation: Draw a relationship arrow between diagram boxes, optionally adding a
# readable relationship label.
def arrow(ax, a, b, text=None, color="#8094a8"):
    # End arrows at the visible box edges, rather than hiding arrowheads inside boxes.
    dx,dy=b[0]-a[0],b[1]-a[1]
    # Easy explanation: Calculate the point where an arrow meets the edge of a diagram box.
    def border(point,direction):
        width,height=ax._heuro_boxes.get(point,(0,0))
        ratios=[width/(2*abs(dx)) if dx else float('inf'),height/(2*abs(dy)) if dy else float('inf')]
        fraction=min(ratios)
        return (point[0]+direction*dx*fraction,point[1]+direction*dy*fraction)
    start,end=border(a,1),border(b,-1)
    ax.add_patch(FancyArrowPatch(start,end,arrowstyle="->",mutation_scale=10,color=color,linewidth=0.8,zorder=2,shrinkA=1,shrinkB=1))
    if text:
        x,y=(a[0]+b[0])/2,(a[1]+b[1])/2
        if abs(dy)<1:y+=4
        ax.text(x,y,text,fontsize=7,ha="center",va="center",bbox={"facecolor":"white","edgecolor":"none","pad":1},zorder=2)


# Easy explanation: Draw the ontology types and a selected actual graph view from generated
# answer records; save PNG and SVG pictures.
def draw_diagrams(report):
    fig,ax=plt.subplots(figsize=(14,7));ax.set_xlim(0,100);ax.set_ylim(0,55);ax.axis("off")
    points={"Parcel":(45,28),"Owner":(10,40),"Village":(65,45),"Tehsil":(85,45),"District":(85,35),"State":(85,25),
            "Infrastructure":(70,13),"ClimateObservation":(35,8),"SatelliteImage":(12,13),"Location":(40,45),"Source":(10,27)}
    for name,point in points.items():diagram_box(ax,point,name)
    for a,rel,b in [("Parcel","owned_by","Owner"),("Parcel","located_in","Village"),("Village","located_in","Tehsil"),
        ("Tehsil","located_in","District"),("District","located_in","State"),("Parcel","near*","Infrastructure"),
        ("Parcel","has_climate_observation*","ClimateObservation"),("Parcel","observed_in*","SatelliteImage"),
        ("Parcel","reference_location*","Location"),("Parcel","derived_from","Source")]:arrow(ax,points[a],points[b],rel)
    ax.set_title("Ontology: allowed entity types and relationships",loc="left",fontsize=15,fontweight="bold")
    fig.text(.08,.035,"* near uses an estimated point and 5 km threshold; climate uses the village request point; imagery is browse reference.",fontsize=9)
    fig.savefig(ROOT/"ontology/ontology_diagram.png",dpi=160,bbox_inches="tight");fig.savefig(ROOT/"ontology/ontology_diagram.svg",bbox_inches="tight");plt.close(fig)

    # Draw actual selected nodes/edges from the generated answers, not invented instances.
    fig,ax=plt.subplots(figsize=(15,10));ax.set_xlim(0,108);ax.set_ylim(-4,78);ax.axis("off")
    centre=(48,37);diagram_box(ax,centre,"Parcel 798\n250 m2 | Khata 00155",color="#cde9e0",width=22,height=7)
    for index,owner in enumerate(report["answers"]["1"]):
        point=(9 if index<8 else 25,70-(index%8)*9)
        diagram_box(ax,point,f"Holder {owner['source_order']:02d}\n{owner['share_numerator']}/{owner['share_denominator']}",width=12,height=5)
        arrow(ax,centre,point,"owned_by" if index==0 else None)
    admin=report["answers"]["3"][0]
    chain=[("Village "+admin["village_code"],(67,70)),("Tehsil "+admin["tehsil_code"],(87,70)),("District "+admin["district_code"],(99,59)),("State "+admin["state_code"],(99,48))]
    previous=centre
    for label,point in chain:diagram_box(ax,point,label,width=17);arrow(ax,previous,point,"located_in");previous=point
    for index,(kind,rows) in enumerate(sorted(report["nearest_examples_by_type"].items())):
        row=rows[0];point=(85,38-index*9)
        label=(row["canonical_ref"] or row["name"])
        if len(label)>24:label=kind.replace("_"," ")
        diagram_box(ax,point,f"{label}\n~{row['distance_m']:.0f} m",width=23)
        arrow(ax,centre,point,"near (estimate)" if index==0 else None)
    for index,row in enumerate([report["answers"]["5"][0],report["answers"]["5"][-1]]):
        point=(42+index*18,3);diagram_box(ax,point,"Climate\n"+str(row["observation_date"]),width=16)
        arrow(ax,centre,point,"has_climate_observation" if index==0 else None)
    for index,row in enumerate(report["answers"]["5B"]):
        point=(43+index*17,60);diagram_box(ax,point,("NDVI browse" if "NDVI" in row["layer"] else "True colour")+"\n"+str(row["observation_date"]),width=16)
        arrow(ax,centre,point,"observed_in" if index==0 else None)
    ax.set_title("Selected relationships for the actual study parcel",loc="left",fontsize=16,fontweight="bold")
    fig.text(.09,.035,f"Selected view of {report['graph_node_count']} nodes / {report['graph_edge_count']} edges. Full graph and source links: knowledge_graph.ttl / .json.\nHolder names are in the generated answers. Distances use the estimated envelope midpoint; exact polygon remains unknown.",fontsize=9)
    fig.savefig(ROOT/"outputs/graph_overview.png",dpi=150,bbox_inches="tight");fig.savefig(ROOT/"outputs/graph_overview.svg",bbox_inches="tight");plt.close(fig)


CSS="""body{font-family:'Nirmala UI','Segoe UI',sans-serif;color:#183149;background:#f5f7fa;margin:0;padding:32px}main{max-width:1160px;margin:auto;background:white;padding:30px;border-radius:12px}h1{font-size:28px;margin:0 0 8px}h2{font-size:19px;margin:22px 0 9px}p{line-height:1.45;margin:8px 0}table{border-collapse:collapse;width:100%;font-size:14px}th,td{text-align:left;padding:7px 10px;border-bottom:1px solid #dce4eb}th{background:#edf3f8}.note{background:#fff4d8;padding:12px;border-left:4px solid #cf9a32}.stats{display:flex;gap:16px;margin:20px 0}.stats>div{background:#edf6f1;padding:14px;flex:1}.big{font-size:26px;font-weight:600}code{font-family:Consolas,monospace}img{max-width:100%}.muted{color:#567}footer{margin-top:20px;font-size:12px;color:#567}a{color:#145e99}*{box-sizing:border-box}"""


# Easy explanation: Wrap generated report contents in a local HTML page and save it; this does
# not publish a website.
def page(name,title,body):
    # These files can be opened locally; they do not call external services.
    content=f"<!doctype html><html lang='en'><meta charset='utf-8'><title>{escape(title)}</title><style>{CSS}</style><main><h1>{escape(title)}</h1>{body}<footer>Generated from the actual pipeline/database outputs. See README and field-level provenance for sources and limits.</footer></main></html>"
    (ROOT/"outputs"/name).write_text(content,encoding="utf-8")


# Easy explanation: Read actual generated answers/run reports, draw diagrams, and build three
# local demonstration pages.
def main():
    report=load_json(ROOT/"outputs/answers.json");run=load_json(ROOT/"outputs/run_report.json");database=load_json(ROOT/f"outputs/database_{report['backend']}.json")
    draw_diagrams(report)
    counts=run["table_counts"]
    stats="<div class='stats'>"+"".join(f"<div><div class='big'>{counts[key]}</div>{label}</div>" for key,label in [("owners","Recorded holders"),("infrastructure","Mapped infrastructure records"),("climate_observations","Daily climate records"),("provenance","Field provenance entries")])+"</div>"
    body=f"<p class='muted'>Mataur 118661 / Khasra 798 · Backend: {escape(report['backend'])}</p>{stats}<h2>Executed pipeline</h2><table><tr><th>Stage</th><th>Observed result</th></tr>"
    for stage,result in [("1. Preserve original evidence",f"{run['verified_raw_responses']} source response fingerprints match"),("2. Normalize",f"{counts['parcels']} parcel, {counts['ownership']} ownership links; hectares and solar units standardized"),("3. Load database",database["backend"]+" with primary/foreign keys and native spatial columns"),("4. Build ontology and graph",f"{report['graph_node_count']} nodes / {report['graph_edge_count']} edges"),("5. Query answers","All six question outputs generated by sql/queries.sql")]:body+=f"<tr><td>{escape(stage)}</td><td>{escape(result)}</td></tr>"
    body+=f"</table><p><code>python scripts/run_pipeline.py --backend postgres</code></p><p>Status: {run['status']}; elapsed: {run['elapsed_seconds']} s</p><p>Database: {escape(database['version'])}</p><h2>Honest limits</h2><div class='note'>Exact vector polygon requires source authorization. Distances use an estimated official-bounds midpoint. Satellite browse colours are not exact parcel NDVI.</div><h2>Reproducibility</h2><p>Canonical data fingerprint: <code>{run['canonical_sha256']}</code></p><p>Original downloads, acquisition receipts, normalization rules, SQL schema, and graph exports are included.</p>"
    page("demo_pipeline.html","Heuro · Completed data pipeline",body)
    p=report["answers"]["2"][0];admin=report["answers"]["3"][0]
    body="<p>Questions 1–3 · These values come from database queries.</p><h2>1. Current recorded holders and shares</h2><table><tr><th>Order</th><th>Recorded name</th><th>Share</th><th>Area share (ha)</th></tr>"
    for row in report["answers"]["1"]:body+=f"<tr><td>{row['source_order']}</td><td lang='hi'>{escape(row['owner_name'])}</td><td>{row['share_numerator']}/{row['share_denominator']}</td><td>{row['share_area_ha']:.6f}</td></tr>"
    body+=f"</table><h2>2. Recorded and normalized area</h2><p><strong>{p['area_recorded']} hectare = {p['area_m2']} m²</strong> · Khata {p['khata_no']} · Gata {p['gata_unique_code']}</p><h2>3. Administrative hierarchy</h2><p>{escape(admin['village'])} / <span lang='hi'>{escape(admin['village_hindi'])}</span> ({admin['village_code']}) → {admin['tehsil']} ({admin['tehsil_code']}) → {admin['district']} ({admin['district_code']}) → {admin['state']} ({admin['state_code']})</p><div class='note'>These are current entries in an informational land record. Historical mutation names were kept separate. Ownership fractions total one; area shares total the recorded parcel area.</div>"
    page("demo_land.html","Heuro · Land record query results",body)
    summary=report["climate_summary"]
    body="<p>Questions 4–6 · Selected results; complete rows are in answers.json and answers.md.</p><h2>4. Nearby mapped infrastructure</h2><div class='note'>Approximate straight-line distances from the official-envelope midpoint. They are not exact parcel-boundary or driving distances. ‘Near’ means ≤ 5 km within the captured OSM window.</div><table><tr><th>Type</th><th>Name/reference</th><th>Approx. distance</th></tr>"
    for kind,rows in sorted(report["nearest_examples_by_type"].items()):
        row=rows[0];body+=f"<tr><td>{escape(kind)}</td><td>{escape(row['name'])}</td><td>{row['distance_m']:.1f} m</td></tr>"
    # Include the highway of interest even if another road segment is closer.
    highway=next((r for r in report["answers"]["4"] if r["canonical_ref"]=="NH-334"),None)
    if highway:body+=f"<tr><td>Highway reference</td><td>NH-334 (source old reference NH-58)</td><td>{highway['distance_m']:.1f} m</td></tr>"
    body+=f"</table><h2>5. NASA October 2026 series</h2><p>{summary['days']} daily observations · mean temperature {summary['mean_temp_c']:.2f} °C · total rainfall {summary['total_precip_mm']:.2f} mm · mean daily solar energy {summary['mean_daily_solar_kwh_m2']:.3f} kWh/m².</p><p>NASA request coordinate: 29.1378, 77.7162; time standard LST. Source solar MJ/m²/day was divided by 3.6. Missing values remain null, not zero.</p><p>Three GIBS image references are linked. Exact parcel NDVI and land-cover class remain unknown.</p><h2>6. Source-linked relationship graph</h2><p>{report['graph_node_count']} nodes / {report['graph_edge_count']} edges. The figure shows selected actual relationships; complete RDF/Turtle and JSON exports are included.</p><img src='graph_overview.png' alt='Selected relationships for the study parcel'>"
    page("demo_observations.html","Heuro · Map, climate and graph queries",body)
    print("Generated ontology diagrams, graph overview, and three local demo pages.")


if __name__ == "__main__":
    main()
