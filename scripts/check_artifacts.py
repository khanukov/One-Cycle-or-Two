"""Check packaging, cross-references and the file manifest, not theorems."""
import hashlib
from html import escape
import json
from pathlib import Path
import re
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]


def require(test, description):
    if not test:
        raise SystemExit(description)


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def check_paper(folder, archive, metadata, citations):
    tex = read(f"{folder}/main.tex")
    title = re.search(r"\\newcommand\{\\PaperTitle\}\{([^}]+)\}", tex)[1]
    abstract = tex.split("% BEGIN ABSTRACT\n", 1)[1].split("\n% END ABSTRACT", 1)[0]
    require(abstract in read(metadata), f"Abstract mismatch in {folder}")
    for name in ["README.md", "RELEASE_NOTES.md", metadata, f"{folder}/cite-this-work.bib", *citations]:
        require(title in read(name), "Title mismatch in " + name)
    with ZipFile(ROOT / folder / archive) as z:
        require(z.namelist() == ["main.tex"] and
                z.read("main.tex") == (ROOT / folder / "main.tex").read_bytes(),
                "Packaged TeX does not match the source")
    bib = re.findall(r"\\bibitem\{([^}]+)\}", tex)
    cited = {key.strip() for group in re.findall(r"\\cite(?:\[[^\]]*\])?\{([^}]+)\}", tex)
             for key in group.split(",")}
    require(bool(bib) and len(bib) == len(set(bib)) and cited == set(bib),
            "Unresolved, repeated or unused bibliography key")
    print(f"{folder} archive, metadata and {len(bib)} bibliography keys agree")


def check_deposit(archive, cff, pdf):
    """Keep the manuscript separate from its supporting software release."""
    fields = read("metadata/Zenodo-preprint.txt")
    paper = json.loads(read("metadata/Zenodo-preprint.json"))["metadata"]
    doi = "10.5281/zenodo.25761199"
    software, preferred = cff.split("preferred-citation:", 1)
    manuscript_bib, archive_bib = read("paper/cite-this-work.bib").split("@misc{", 1)
    require(archive["upload_type"] == "software" and archive["license"] == "mit"
            and f'doi: "{doi}"' in software and f"doi = {{{doi}}}" in archive_bib
            and doi not in preferred and doi not in manuscript_bib
            and doi not in paper.get("doi", ""), "Software DOI must identify only the archive")
    require(paper["upload_type"] == "publication" and paper["publication_type"] == "preprint"
            and paper["access_right"] == "open" and paper["license"] == "cc-by-4.0"
            and paper["creators"] == archive["creators"] and paper["title"] in preferred
            and paper["keywords"] == archive["keywords"], "Preprint metadata mismatch")
    require({"identifier": doi, "relation": "isSupplementedBy", "resource_type": "software"}
            in paper["related_identifiers"], "Missing link to the supporting software")
    description = fields.split("\nDescription\n", 1)[1].split("\n\nLicense\n", 1)[0]
    require(paper["description"] == "\n".join(
        f"<p>{escape(p, quote=False)}</p>" for p in description.split("\n\n")
    ), "Preprint descriptions differ")
    for item in (paper["title"], paper["creators"][0]["orcid"], *paper["keywords"],
                 "Publication date\n" + paper["publication_date"], "Version\n" + paper["version"],
                 "CC BY 4.0",
                 "Is supplemented by", doi, hashlib.sha256((ROOT / pdf).read_bytes()).hexdigest()):
        require(item in fields, f"Missing or outdated Zenodo form value: {item}")
    for name in ("README.md", "RELEASE_NOTES.md", "metadata/arXiv-metadata.txt"):
        require(f"https://doi.org/{doi}" in read(name), "Missing software DOI in " + name)
    print("Preprint fields, release PDF and software citation agree")


def main():
    seen = set()
    for line in read("SHA256SUMS").splitlines():
        digest, name = line.split("  ", 1)
        require(name not in seen and not Path(name).is_absolute() and
                ".." not in Path(name).parts, f"Invalid or repeated path {name}")
        seen.add(name)
        actual = hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
        require(actual == digest, f"Checksum mismatch for {name}")
    required = {p.relative_to(ROOT).as_posix() for sub in ("checks", "paper", "metadata", "scripts", "lean")
                for p in (ROOT / sub).rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix not in (".aux", ".out")
                and not (sub == "paper" and p.name in {"main.pdf", "blind.pdf", "main.log", "blind.log"})}
    require(required <= seen, "Missing checksums for " + str(sorted(required - seen)))
    print(f"Verified {len(seen)} SHA-256 checksums")

    check_paper("paper", "One-Cycle-or-Two-arXiv.zip", "metadata/arXiv-metadata.txt",
                ["CITATION.cff", "metadata/Zenodo-preprint.txt", "metadata/Zenodo-preprint.json",
                 ".zenodo.json"])
    cff = read("CITATION.cff")
    pdf = "paper/One-Cycle-or-Two.pdf"
    url = "https://github.com/khanukov/One-Cycle-or-Two/blob/v1.0.0/" + pdf
    require(pdf in seen and url in cff and url in read("paper/cite-this-work.bib"),
            "Check the paper path in both citations")
    require((ROOT / pdf).read_bytes().startswith(b"%PDF-"), "Missing PDF header")
    record = json.loads(read(".zenodo.json"))
    check_deposit(record, cff, pdf)
    require(record["title"] in cff and len(record["creators"]) == 1 and
            record["creators"][0]["orcid"] in cff, "Creator or archive title mismatch")
    for link in re.findall(r"\]\(([^)]+)\)", read("README.md")):
        if not link.startswith(("https://", "#")):
            require((ROOT / link.split("#")[0]).exists(), "Missing README link " + link)
    for link in re.findall(r"\]\(([^)]+)\)", read("checks/COVERAGE.md")):
        require((ROOT / "checks" / link).is_file(), "Missing coverage link " + link)
    print("README and coverage links agree")


if __name__ == "__main__":
    main()
