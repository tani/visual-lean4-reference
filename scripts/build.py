"""Build and verify the complete reference from Lean 4.19.0 sources."""
from pathlib import Path
import base64
import os
import shutil
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parent.parent
REF = ROOT / "reference"
DIST = ROOT / "dist"
PY = sys.executable

def run(args, cwd=ROOT, capture=False):
    print("+", " ".join(str(x) for x in args), flush=True)
    result = subprocess.run(args, cwd=cwd, check=True, text=True,
                            stdout=subprocess.PIPE if capture else None)
    return result.stdout if capture else None

def archive(path, files, prefix, base):
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for p in files:
            z.write(p, f"{prefix}/{p.relative_to(base).as_posix()}")
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None, path

def main():
    version=run(["lean","--version"],cwd=REF,capture=True)
    assert "version 4.19.0" in version, version
    print(version.strip())
    (REF/"cached-proof.lrat").write_bytes(base64.b64decode((REF/"cached-proof.lrat.b64").read_text()))
    run(["lean","Inventory.lean"],cwd=REF)
    output=run(["lean",str(REF/"Examples.lean")],cwd=REF,capture=True)
    assert "declaration uses 'sorry'" not in output
    for source, target in [("Examples.lean","states.raw"),("Diagnostics.lean","diagnostics.raw")]:
        (REF/target).write_text(run(["lean","--run","Extract.lean",str(REF/source)],cwd=REF,capture=True))
    for script in ["check_failures.py","model.py","make_doc.py"]:
        run([PY,script],cwd=REF)
    # The fresh check independently reruns Lean and compares the regenerated document metadata.
    log=run([PY,"verify.py","--fresh"],cwd=REF,capture=True)
    (REF/"verification.txt").write_text(log)
    print(log, end="")
    run([PY,"-c","import typst; typst.compile('Visual-Lean4-Reference.typ', output='Visual-Lean4-Reference.pdf')"],cwd=REF)
    # Include the reconstructed sources and generated proof-state data in the downloadable source archive.
    ref_files = ["Examples.lean","Diagnostics.lean","Extract.lean","Inventory.lean","cached-proof.lrat",
                 "cached-proof.lrat.b64","check_failures.py","model.py","manual_checks.py","make_doc.py","verify.py",
                 "descriptions.tsv","previous.typ","operations.tsv","operation_figures.typ","proofgraph.py","Visual-Lean4-Reference.typ","Visual-Lean4-Reference.pdf",
                 "inventory.json","states.raw","diagnostics.raw","failures.json","records.json","coverage.json","verification.txt"]
    deliver=REF/"deliver"
    # The downloadable reference archive has its toolchain and rebuild instructions at archive root.
    shutil.copyfile(ROOT/"lean-toolchain", REF/"lean-toolchain")
    shutil.copyfile(ROOT/"requirements.txt", REF/"requirements.txt")
    (REF/"README.md").write_text(
        "# Visual Lean 4 Reference\n\nLean 4.19.0. Run from this directory:\n\n"
        "- python -m pip install -r requirements.txt\n"
        "- python verify.py --fresh\n"
        "- typst compile Visual-Lean4-Reference.typ\n\n"
        "The repository includes the complete HTML build pipeline.\n"
        "https://github.com/tani/visual-lean4-reference\n")
    files=[REF/n for n in ref_files+["README.md","lean-toolchain","requirements.txt"]]
    archive(deliver/"Visual-Lean4-Reference.zip",files,"Visual-Lean4-Reference",REF)
    if DIST.exists(): shutil.rmtree(DIST)
    DIST.mkdir()
    for p in (ROOT/"web").iterdir(): shutil.copyfile(p,DIST/p.name)
    run([PY,str(ROOT/"scripts/export_diagrams.py"),str(REF),str(DIST/"diagrams")])
    run([PY,str(ROOT/"scripts/export_html.py"),str(REF),str(DIST)])
    run([PY,str(ROOT/"scripts/check_export.py"),str(REF),str(DIST)])
    # Static Pages export: no server dependencies, all relative URLs.
    (DIST/".nojekyll").touch()
    html_zip=DIST/"downloads/Visual-Lean4-HTML.zip"
    archive(html_zip,[p for p in sorted(DIST.rglob("*")) if p.is_file() and p!=html_zip],
            "Visual-Lean4-HTML",DIST)
    print("PASS: offline HTML archive and complete static site", DIST)

if __name__=="__main__":
    main()
