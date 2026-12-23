"""Acquire official desktop fonts locally. No font files are committed or exported."""
import hashlib
import io
import json
from pathlib import Path
from urllib.request import urlopen, Request
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
DEST = ROOT / "assets" / "fonts"
SOURCES = [
    ("Inter 4.1", "https://github.com/rsms/inter/releases/download/v4.1/Inter-4.1.zip",
     "9883fdd4a49d4fb66bd8177ba6625ef9a64aa45899767dde3d36aa425756b11e",
     ["Inter-Regular.ttf", "Inter-Bold.ttf", "Inter-Italic.ttf", "Inter-BoldItalic.ttf"], "extras/ttf/"),
    ("Source Serif 4.005", "https://github.com/adobe-fonts/source-serif/releases/download/4.005R/source-serif-4.005_Desktop.zip",
     "549fdb8f9a682bd06944298621404969f6de77c2e422ff3b8244a1dcd6a0c425",
     ["SourceSerif4-Regular.ttf", "SourceSerif4-Bold.ttf", "SourceSerif4-It.ttf", "SourceSerif4-BoldIt.ttf"], "/TTF/"),
    ("IBM Plex Mono 2.5.0", "https://github.com/IBM/plex/releases/download/%40ibm/plex-mono%402.5.0/ibm-plex-mono.zip",
     "6d23f01257663d8cc49a0d64c22ced630b79e0e2a0ac08a0da86e9a38bbc481c",
     ["IBMPlexMono-Regular.ttf", "IBMPlexMono-Bold.ttf", "IBMPlexMono-Italic.ttf", "IBMPlexMono-BoldItalic.ttf"], "/fonts/complete/ttf/"),
]
def digest(data):
    return hashlib.sha256(data).hexdigest()

def verify():
    records = json.loads((DEST/"font-lock.json").read_text())
    if len(records) != len(SOURCES):
        raise RuntimeError("Incomplete font lock")
    for record, (family,url,sha,filenames,_) in zip(records,SOURCES):
        if (record["family"],record["source"],record["archive_sha256"]) != (family,url,sha) or set(record["files"])!=set(filenames):
            raise RuntimeError("Font lock mismatch")
        for name,value in record["files"].items():
            if digest((DEST/name).read_bytes())!=value:
                raise RuntimeError(f"Local font hash mismatch: {name}")
    return records

def main():
    DEST.mkdir(parents=True, exist_ok=True)
    records = []
    for family, url, expected, filenames, directory in SOURCES:
        with urlopen(Request(url, headers={"User-Agent": "MEISTER-publications/1.0.0"}), timeout=90) as response:
            data = response.read()
        if digest(data) != expected:
            raise RuntimeError(f"Archive hash mismatch: {family}; inspect upstream release before changing the lock.")
        with ZipFile(io.BytesIO(data)) as archive:
            members = archive.namelist()
            licenses = [x for x in members if Path(x).name.lower() in ("license.txt", "license.md", "ofl.txt", "ofl.md") and not x.endswith("/")]
            if not licenses:
                raise RuntimeError(f"No original license in {family} archive")
            license_dir = DEST / "licenses" / family.replace(" ", "_")
            license_dir.mkdir(parents=True, exist_ok=True)
            for i, member in enumerate(licenses):
                (license_dir / f"{i}-{Path(member).name}").write_bytes(archive.read(member))
            files = {}
            for name in filenames:
                matches = [x for x in members if Path(x).name == name and directory in x]
                if len(matches) != 1:
                    raise RuntimeError(f"Ambiguous or missing desktop font: {name}: {matches}")
                content = archive.read(matches[0])
                if content[:4] != b"\x00\x01\x00\x00":
                    raise RuntimeError(f"Not a TrueType font: {name}")
                (DEST / name).write_bytes(content)
                files[name] = digest(content)
            records.append({"family":family,"source":url,"archive_sha256":expected,"files":files,
                            "licenses":[digest(archive.read(x)) for x in licenses]})
    (DEST/"font-lock.json").write_text(json.dumps(records,indent=2)+"\n")
    verify()
    print("Verified official archives and installed 12 desktop fonts locally.")

if __name__ == "__main__":
    main()
