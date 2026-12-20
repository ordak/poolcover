"""Smoke test verifying rolled-up TTL, interactive HTML, and Mermaid outputs generate cleanly."""

from pathlib import Path
import tempfile
import rdflib
from ontology.viz import generate


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent.parent
    with tempfile.TemporaryDirectory() as tmp:
        out_dir = Path(tmp)
        ttl_path = generate.write_rollup_ttl(repo_root, out_dir)
        html_path = generate.write_html(repo_root, out_dir)
        mmd_path = generate.write_mermaid(repo_root, out_dir)

        # Verify rolled-up TTL parses cleanly with rdflib
        g = rdflib.Graph().parse(str(ttl_path), format="turtle")
        assert len(g) > 150, f"Expected >150 triples in rolled-up TTL, got {len(g)}"

        # Verify HTML contains vis-network and node data
        html_txt = html_path.read_text(encoding="utf-8")
        assert "vis-network" in html_txt and "VingliReel" in html_txt

        # Verify Mermaid contains flowchart and subgraphs
        mmd_txt = mmd_path.read_text(encoding="utf-8")
        assert "```mermaid" in mmd_txt and "flowchart LR" in mmd_txt

        print(f"Viz smoke test OK: {len(g)} rolled-up triples, HTML={len(html_txt)}B, Mermaid={len(mmd_txt)}B")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
