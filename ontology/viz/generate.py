"""Generate rolled-up Turtle, interactive HTML, and Mermaid visualizations from the poolcover RDF graph."""

import argparse
import html as html_lib
import json
import os
from pathlib import Path
import rdflib
from rdflib.namespace import RDF, RDFS, OWL

PC = rdflib.Namespace("https://ordak.github.io/poolcover/ontology#")
EX = rdflib.Namespace("https://ordak.github.io/poolcover/existing#")
REQ = rdflib.Namespace("https://ordak.github.io/poolcover/requirements#")
S4SYST = rdflib.Namespace("https://saref.etsi.org/saref4syst/")
OSLC_RM = rdflib.Namespace("http://open-services.net/ns/rm#")
PROV = rdflib.Namespace("http://www.w3.org/ns/prov#")

EDGE_PREDICATES = [
    (PC.hasInterface, "hasInterface"),
    (PC.constrainedBy, "constrainedBy"),
    (PC.hasLiveRevision, "hasLiveRevision"),
    (PC.hasArchivedRevision, "hasArchivedRevision"),
    (PC.wasRevisionOf, "wasRevisionOf"),
    (PC.hasSubsystem, "hasSubsystem"),
    (PC.connectsToInterface, "connectsToInterface"),
    (PC.connectsToSystem, "connectsToSystem"),
    (PC.hasVerification, "hasVerification"),
    (PC.forRequirement, "forRequirement"),
]

NODE_CLASSES = [
    (PC.ExistingEntity, "ExistingEntity"),
    (PC.PhysicalInterface, "PhysicalInterface"),
    (PC.Requirement, "Requirement"),
    (PC.Solution, "Solution"),
    (PC.LiveRevision, "LiveRevision"),
    (PC.ArchivedRevision, "ArchivedRevision"),
    (PC.Subsystem, "Subsystem"),
    (PC.Verification, "Verification"),
]


def load_graph(repo_root: Path, include_schema: bool = False) -> rdflib.Graph:
    g = rdflib.Graph()
    g.bind("pc", PC)
    g.bind("ex", EX)
    g.bind("req", REQ)
    g.bind("s4syst", S4SYST)
    g.bind("oslc_rm", OSLC_RM)
    g.bind("prov", PROV)
    g.bind("owl", OWL)

    files = []
    if include_schema:
        files.append(repo_root / "ontology" / "schema.ttl")
    files.extend(sorted((repo_root / "existing").glob("*.ttl")))
    files.extend(sorted((repo_root / "requirements").glob("*.ttl")))
    files.extend(sorted((repo_root / "solutions").glob("*/solution.ttl")))

    for f in files:
        g.parse(str(f), format="turtle")
    return g


def short_id(uri) -> str:
    s = str(uri)
    return s.split("#")[-1] if "#" in s else s.rsplit("/", 1)[-1]


def node_label(g: rdflib.Graph, node) -> str:
    rid = g.value(node, PC.id)
    lbl = g.value(node, RDFS.label)
    if rid and lbl:
        return f"{rid}: {lbl}"
    if lbl:
        return str(lbl)
    return short_id(node)


def classify_node(g: rdflib.Graph, node) -> str:
    types = set(g.objects(node, RDF.type))
    for cls, name in NODE_CLASSES:
        if cls in types:
            return name
    return "Other"


def write_rollup_ttl(repo_root: Path, out_dir: Path) -> Path:
    g = load_graph(repo_root, include_schema=True)
    out_path = out_dir / "poolcover_graph.ttl"
    g.serialize(destination=str(out_path), format="turtle")
    return out_path


def write_mermaid(repo_root: Path, out_dir: Path) -> Path:
    g = load_graph(repo_root, include_schema=False)

    def m_id(node) -> str:
        return "n_" + "".join(c if c.isalnum() else "_" for c in short_id(node))

    def m_lbl(text: str) -> str:
        return text.replace('"', "'").replace("\n", " ")

    lines = [
        "# Pool Cover Systems Ontology Graph",
        "",
        "*Auto-generated via `bazel run //ontology/viz:mermaid`.*",
        "",
        "```mermaid",
        "flowchart LR",
    ]

    groups = {
        "Existing Context": [PC.ExistingEntity, PC.PhysicalInterface],
        "Requirements": [PC.Requirement],
        "Solutions & Subsystems": [PC.Solution, PC.LiveRevision, PC.ArchivedRevision, PC.Subsystem],
    }

    included_nodes = set()
    for title, classes in groups.items():
        sg_id = "sg_" + "".join(c if c.isalnum() else "_" for c in title)
        lines.append(f'    subgraph {sg_id}["{title}"]')
        for cls in classes:
            for node in sorted(g.subjects(RDF.type, cls), key=str):
                included_nodes.add(node)
                lbl = m_lbl(node_label(g, node))
                lines.append(f'        {m_id(node)}["{lbl}"]')
        lines.append("    end")

    for pred, plabel in EDGE_PREDICATES:
        if pred in (PC.hasVerification, PC.forRequirement):
            continue
        for s, _, o in sorted(g.triples((None, pred, None)), key=lambda t: (str(t[0]), str(t[2]))):
            if s in included_nodes and o in included_nodes:
                lines.append(f"    {m_id(s)} -->|{plabel}| {m_id(o)}")

    # Show direct verified edges from LiveRevision -> Requirement with status
    for rev in sorted(g.subjects(RDF.type, PC.LiveRevision), key=str):
        for ver in sorted(g.objects(rev, PC.hasVerification), key=str):
            req = g.value(ver, PC.forRequirement)
            st = g.value(ver, PC.verificationStatus)
            if req in included_nodes and st:
                st_name = short_id(st)
                lines.append(f"    {m_id(rev)} -.->|{st_name}| {m_id(req)}")

    lines.extend(["```", ""])
    out_path = out_dir / "poolcover_graph.md"
    out_path.write_text("\n".join(lines), encoding="utf-8")
    return out_path


def write_html(repo_root: Path, out_dir: Path) -> Path:
    g = load_graph(repo_root, include_schema=False)

    palette = {
        "ExistingEntity":    {"bg": "#10b981", "border": "#047857", "shape": "box"},
        "PhysicalInterface": {"bg": "#6ee7b7", "border": "#059669", "shape": "ellipse"},
        "Requirement":       {"bg": "#3b82f6", "border": "#1d4ed8", "shape": "box"},
        "Solution":          {"bg": "#f59e0b", "border": "#b45309", "shape": "diamond"},
        "LiveRevision":      {"bg": "#f97316", "border": "#c2410c", "shape": "box"},
        "ArchivedRevision":  {"bg": "#94a3b8", "border": "#475569", "shape": "box"},
        "Subsystem":         {"bg": "#8b5cf6", "border": "#6d28d9", "shape": "box"},
        "Verification":      {"bg": "#22c55e", "border": "#15803d", "shape": "dot"},
    }

    nodes_set = set()
    for cls, _ in NODE_CLASSES:
        nodes_set.update(g.subjects(RDF.type, cls))

    nodes_data = []
    for node in sorted(nodes_set, key=str):
        group = classify_node(g, node)
        style = dict(palette.get(group, {"bg": "#cbd5e1", "border": "#475569", "shape": "box"}))
        if group == "Verification":
            st = short_id(g.value(node, PC.verificationStatus) or "")
            if st == "Partial":
                style["bg"], style["border"] = "#eab308", "#a16207"
            elif st == "Failed":
                style["bg"], style["border"] = "#ef4444", "#b91c1c"
            elif st in ("Open", "Waived"):
                style["bg"], style["border"] = "#94a3b8", "#475569"

        props = {}
        for p, o in sorted(g.predicate_objects(node), key=lambda x: (str(x[0]), str(x[1]))):
            if p == RDF.type:
                continue
            pname = short_id(p)
            val = short_id(o) if isinstance(o, rdflib.URIRef) else str(o)
            props.setdefault(pname, []).append(val)

        nodes_data.append({
            "id": str(node),
            "label": node_label(g, node),
            "group": group,
            "shape": style["shape"],
            "color": {"background": style["bg"], "border": style["border"]},
            "font": {"color": "#0f172a" if group in ("PhysicalInterface", "Verification") else "#ffffff", "size": 13},
            "props": props,
        })

    edges_data = []
    for pred, plabel in EDGE_PREDICATES:
        for s, _, o in sorted(g.triples((None, pred, None)), key=lambda t: (str(t[0]), str(t[2]))):
            if s in nodes_set and o in nodes_set:
                edges_data.append({
                    "from": str(s),
                    "to": str(o),
                    "label": plabel,
                    "arrows": "to",
                    "dashes": pred in (PC.hasVerification, PC.forRequirement),
                    "font": {"size": 10, "align": "middle", "color": "#64748b"},
                    "color": {"color": "#94a3b8", "highlight": "#0f172a"},
                })

    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<title>Pool Cover Systems Ontology Graph</title>
<script src="https://unpkg.com/vis-network/standalone/umd/vis-network.min.js"></script>
<style>
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; font-family: system-ui, -apple-system, sans-serif; display: flex; height: 100vh; background: #f8fafc; color: #0f172a; }}
  #sidebar {{ width: 340px; padding: 16px; background: #ffffff; border-right: 1px solid #e2e8f0; overflow-y: auto; display: flex; flex-direction: column; gap: 12px; }}
  #network {{ flex: 1; height: 100%; }}
  h1 {{ font-size: 16px; margin: 0; }}
  h2 {{ font-size: 13px; margin: 8px 0 4px; color: #475569; text-transform: uppercase; letter-spacing: 0.04em; }}
  .filters {{ display: flex; flex-direction: column; gap: 6px; font-size: 13px; }}
  .badge {{ display: inline-block; width: 10px; height: 10px; border-radius: 2px; margin-right: 6px; }}
  #details {{ font-size: 13px; background: #f1f5f9; padding: 12px; border-radius: 8px; line-height: 1.45; }}
  #details dt {{ font-weight: 600; color: #334155; margin-top: 6px; }}
  #details dd {{ margin: 2px 0 0 0; word-break: break-word; color: #0f172a; }}
  button {{ padding: 6px 10px; border: 1px solid #cbd5e1; background: #fff; border-radius: 6px; cursor: pointer; font-size: 12px; }}
  button:hover {{ background: #f1f5f9; }}
</style>
</head>
<body>
<div id="sidebar">
  <h1>Pool Cover Systems Ontology</h1>
  <div style="font-size:12px;color:#64748b;">{len(nodes_data)} nodes · {len(edges_data)} edges · click a node to inspect</div>
  <div>
    <button onclick="network.fit()">Fit Graph</button>
  </div>
  <h2>Filter Layers</h2>
  <div class="filters" id="filters"></div>
  <h2>Selected Node</h2>
  <div id="details">Click any node in the graph to inspect its summary, metrics, and linked repo paths.</div>
</div>
<div id="network"></div>
<script>
const allNodes = {json.dumps(nodes_data)};
const allEdges = {json.dumps(edges_data)};
const groups = [...new Set(allNodes.map(n => n.group))];
const activeGroups = new Set(groups);
// Hide individual Verification nodes by default for a cleaner high-level view (toggleable!)
activeGroups.delete("Verification");

const filtersEl = document.getElementById("filters");
for (const g of groups) {{
  const sample = allNodes.find(n => n.group === g);
  const label = document.createElement("label");
  const cb = document.createElement("input");
  cb.type = "checkbox";
  cb.checked = activeGroups.has(g);
  cb.onchange = () => {{
    if (cb.checked) activeGroups.add(g); else activeGroups.delete(g);
    render();
  }};
  const badge = document.createElement("span");
  badge.className = "badge";
  badge.style.background = sample.color.background;
  label.append(cb, " ", badge, g);
  filtersEl.append(label);
}}

const nodesDS = new vis.DataSet();
const edgesDS = new vis.DataSet();
const network = new vis.Network(
  document.getElementById("network"),
  {{ nodes: nodesDS, edges: edgesDS }},
  {{
    physics: {{ solver: "forceAtlas2Based", stabilization: {{ iterations: 200 }} }},
    interaction: {{ hover: true, navigationButtons: true }},
    edges: {{ smooth: {{ type: "dynamic" }} }}
  }}
);

function render() {{
  const visible = allNodes.filter(n => activeGroups.has(n.group));
  const ids = new Set(visible.map(n => n.id));
  nodesDS.clear();
  edgesDS.clear();
  nodesDS.add(visible);
  edgesDS.add(allEdges.filter(e => ids.has(e.from) && ids.has(e.to)));
}}

network.on("click", params => {{
  const details = document.getElementById("details");
  if (!params.nodes.length) return;
  const node = allNodes.find(n => n.id === params.nodes[0]);
  if (!node) return;
  let html = `<strong>${{node.label}}</strong><div style="color:#64748b;font-size:12px;">${{node.group}}</div><dl>`;
  for (const [k, vals] of Object.entries(node.props)) {{
    html += `<dt>${{k}}</dt><dd>${{vals.join("<br/>")}}</dd>`;
  }}
  html += "</dl>";
  details.innerHTML = html;
}});

render();
</script>
</body>
</html>
"""
    out_path = out_dir / "poolcover_graph.html"
    out_path.write_text(page, encoding="utf-8")
    return out_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate poolcover ontology visualizations.")
    parser.add_argument("--format", choices=["all", "ttl", "html", "mermaid"], default="all")
    parser.add_argument("--out-dir", type=Path, default=None)
    args = parser.parse_args()

    repo_root = Path(os.environ.get("BUILD_WORKSPACE_DIRECTORY", Path(__file__).resolve().parent.parent.parent))
    out_dir = args.out_dir or (repo_root / "ontology" / "viz" / "out")
    out_dir.mkdir(parents=True, exist_ok=True)

    outputs = []
    if args.format in ("all", "ttl"):
        outputs.append(write_rollup_ttl(repo_root, out_dir))
    if args.format in ("all", "html"):
        outputs.append(write_html(repo_root, out_dir))
    if args.format in ("all", "mermaid"):
        outputs.append(write_mermaid(repo_root, out_dir))

    for p in outputs:
        print(f"Generated: {p}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
