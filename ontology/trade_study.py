"""Generate solutions/TRADE_STUDY.md directly from the RDF ontology graph."""

from pathlib import Path
import rdflib
from rdflib.namespace import RDF, RDFS

PC = rdflib.Namespace("https://ordak.github.io/poolcover/ontology#")


def load_graph(repo_root: Path) -> rdflib.Graph:
    g = rdflib.Graph()
    for p in sorted(
        list((repo_root / "existing").glob("*.ttl"))
        + list((repo_root / "requirements").glob("*.ttl"))
        + list((repo_root / "solutions").glob("*/solution.ttl"))
    ):
        g.parse(str(p), format="turtle")
    return g


def short_label(g: rdflib.Graph, node) -> str:
    if node is None:
        return "—"
    lbl = g.value(node, RDFS.label)
    if lbl:
        return str(lbl)
    return str(node).split("#")[-1]


def generate_markdown(repo_root: Path) -> str:
    g = load_graph(repo_root)
    lines = [
        "# Drivetrain Solution Trade Study",
        "",
        "*Auto-generated from the repository RDF ontology (`ontology/trade_study.py`). Do not hand-edit metrics here; update `solutions/*/solution.ttl` and regenerate.*",
        "",
        "## 1. Candidate Solutions Overview",
        "",
        "| Solution | Status | Drivetrain | Active Live Rev(s) | Readiness | Ratio | Min FEM SF | Pod Mass (kg) | Print Vol (cm³) |",
        "|---|---|---|---|---|---|---:|---:|---:|",
    ]

    solutions = sorted(g.subjects(RDF.type, PC.Solution), key=lambda s: str(s))
    for sol in solutions:
        name = short_label(g, sol)
        status = str(g.value(sol, PC.status)).split("#")[-1]
        dtype = str(g.value(sol, PC.drivetrainType) or "—")
        live_revs = sorted(g.objects(sol, PC.hasLiveRevision), key=lambda r: str(g.value(r, PC.revNumber) or ""))
        if not live_revs:
            lines.append(f"| **{name}** | `{status}` | {dtype} | *(none yet)* | — | — | — | — | — |")
            continue
        for rev in live_revs:
            rev_num = str(g.value(rev, PC.revNumber) or "—")
            readiness = str(g.value(rev, PC.readiness)).split("#")[-1]
            ratio = str(g.value(rev, PC.gearRatio) or "—")
            sf = str(g.value(rev, PC.minSafetyFactor) or "—")
            mass = str(g.value(rev, PC.podMassKg) or "—")
            vol = str(g.value(rev, PC.printVolumeCm3) or "—")
            lines.append(
                f"| **{name}** | `{status}` | {dtype} | `{rev_num}` | `{readiness}` | {ratio} | {sf} | {mass} | {vol} |"
            )

    lines += [
        "",
        "## 2. Requirement Verification Matrix (Live Revisions)",
        "",
    ]

    reqs = sorted(g.subjects(RDF.type, PC.Requirement), key=lambda r: str(g.value(r, PC.id) or ""))
    live_cols = []
    for sol in solutions:
        for rev in sorted(g.objects(sol, PC.hasLiveRevision), key=lambda r: str(g.value(r, PC.revNumber) or "")):
            live_cols.append((sol, rev, f"{short_label(g, sol)} (`{g.value(rev, PC.revNumber)}`)"))

    header = "| Req ID | Priority | Requirement | " + " | ".join(c[2] for c in live_cols) + " |"
    sep = "|---|---|---|" + "|".join("---" for _ in live_cols) + "|"
    lines += [header, sep]

    for req in reqs:
        rid = str(g.value(req, PC.id))
        prio = str(g.value(req, PC.priority)).split("#")[-1]
        rlabel = short_label(g, req)
        cells = []
        for _, rev, _ in live_cols:
            st_str = "`—`"
            for ver in g.objects(rev, PC.hasVerification):
                if g.value(ver, PC.forRequirement) == req:
                    st = str(g.value(ver, PC.verificationStatus)).split("#")[-1]
                    st_str = f"`{st}`"
                    break
            cells.append(st_str)
        lines.append(f"| `{rid}` | `{prio}` | {rlabel} | " + " | ".join(cells) + " |")

    lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    import os
    root = Path(os.environ.get("BUILD_WORKSPACE_DIRECTORY", Path(__file__).resolve().parent.parent))
    out = root / "solutions" / "TRADE_STUDY.md"
    out.write_text(generate_markdown(root), encoding="utf-8")
    print(f"Wrote {out}")
