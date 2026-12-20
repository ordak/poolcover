"""Validate the poolcover RDF/OWL/SHACL ontology and cross-check repository artifacts."""

from pathlib import Path
import sys
import rdflib
from rdflib.namespace import RDF, RDFS
from pyshacl import validate as shacl_validate

PC = rdflib.Namespace("https://ordak.github.io/poolcover/ontology#")

PATH_PREDICATES = [
    PC.repoPath,
    PC.specRef,
    PC.cadPath,
    PC.cadScriptPath,
    PC.bomPath,
    PC.femSummaryPath,
    PC.evidencePath,
    PC.usesReference,
    PC.usesShared,
]


def load_data_graph(repo_root: Path) -> rdflib.Graph:
    g = rdflib.Graph()
    ttl_files = sorted(
        list((repo_root / "existing").glob("*.ttl"))
        + list((repo_root / "requirements").glob("*.ttl"))
        + list((repo_root / "solutions").glob("*/solution.ttl"))
    )
    if not ttl_files:
        raise RuntimeError(f"No data .ttl files found under {repo_root}")
    for f in ttl_files:
        g.parse(str(f), format="turtle")
    return g


def check_repo_invariants(g: rdflib.Graph, repo_root: Path) -> list[str]:
    errors: list[str] = []

    # 1. Verify at most one Solution has status pc:PoR
    por_solutions = list(g.subjects(PC.status, PC.PoR))
    if len(por_solutions) > 1:
        errors.append(f"Multiple PoR solutions declared: {por_solutions}")
    elif len(por_solutions) == 0:
        errors.append("No Solution is declared with pc:status pc:PoR.")

    # 2. Verify all repo-relative file paths exist on disk
    for pred in PATH_PREDICATES:
        for subj, _, obj in g.triples((None, pred, None)):
            rel = str(obj)
            target = repo_root / rel
            if not target.exists():
                errors.append(
                    f"Missing repo path referenced by {subj.n3(g.namespace_manager)} "
                    f"{pred.n3(g.namespace_manager)} -> '{rel}'"
                )

    # 3. Verify every P0 requirement has a Verification on the PoR solution's live revision(s)
    p0_reqs = set(g.subjects(PC.priority, PC.P0))
    for sol in por_solutions:
        live_revs = list(g.objects(sol, PC.hasLiveRevision))
        if not live_revs:
            errors.append(f"PoR solution {sol} must have at least 1 pc:LiveRevision.")
        for rev in live_revs:
            verified_reqs: dict[rdflib.URIRef, rdflib.URIRef] = {}
            for ver in g.objects(rev, PC.hasVerification):
                req = g.value(ver, PC.forRequirement)
                st = g.value(ver, PC.verificationStatus)
                if req and st:
                    verified_reqs[req] = st
            missing_p0 = p0_reqs - set(verified_reqs.keys())
            if missing_p0:
                missing_ids = sorted(str(g.value(r, PC.id) or r) for r in missing_p0)
                errors.append(
                    f"PoR live revision {rev.n3(g.namespace_manager)} is missing P0 "
                    f"verification entries for: {', '.join(missing_ids)}"
                )
            readiness = g.value(rev, PC.readiness)
            if readiness == PC.ReadyToPrint:
                for req in p0_reqs:
                    st = verified_reqs.get(req)
                    if st in (PC.Failed, PC.Open):
                        req_id = g.value(req, PC.id) or req
                        errors.append(
                            f"Revision {rev.n3(g.namespace_manager)} is ReadyToPrint "
                            f"but P0 {req_id} has status {st.n3(g.namespace_manager)}."
                        )

    # 4. Verify live revision directory count matches <= 2 on disk per solution
    solutions_dir = repo_root / "solutions"
    for sol_dir in sorted(p for p in solutions_dir.iterdir() if p.is_dir()):
        rev_dirs = sorted(p.name for p in sol_dir.iterdir() if p.is_dir() and p.name.startswith("rev_"))
        if len(rev_dirs) > 2:
            errors.append(
                f"Retention policy violated on disk: {sol_dir.name}/ has {len(rev_dirs)} "
                f"live rev_* directories ({rev_dirs}); max allowed is 2."
            )

    return errors


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent
    schema_graph = rdflib.Graph().parse(str(repo_root / "ontology" / "schema.ttl"), format="turtle")
    shapes_graph = rdflib.Graph().parse(str(repo_root / "ontology" / "shapes.ttl"), format="turtle")
    data_graph = load_data_graph(repo_root)

    conforms, _, results_text = shacl_validate(
        data_graph,
        shacl_graph=shapes_graph,
        ont_graph=schema_graph,
        inference="rdfs",
        abort_on_first=False,
        allow_infos=False,
        allow_warnings=False,
    )

    invariant_errors = check_repo_invariants(data_graph, repo_root)

    if not conforms:
        print("SHACL VALIDATION FAILED:\n", results_text, file=sys.stderr)
    if invariant_errors:
        print("REPOSITORY INVARIANT ERRORS:", file=sys.stderr)
        for err in invariant_errors:
            print(f"  - {err}", file=sys.stderr)

    if not conforms or invariant_errors:
        return 1

    sol_count = len(list(data_graph.subjects(RDF.type, PC.Solution)))
    req_count = len(list(data_graph.subjects(RDF.type, PC.Requirement)))
    ex_count = len(list(data_graph.subjects(RDF.type, PC.ExistingEntity)))
    print(
        f"Ontology OK: {len(data_graph)} triples | "
        f"{ex_count} existing entities | {req_count} requirements | {sol_count} solutions"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
