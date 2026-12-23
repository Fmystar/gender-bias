"""Build the portable publication system and, optionally, the two real research notes.

The only network-dependent step is setup_fonts.py, which is deliberately separate.
All generated assets stay in build/ and no API is called.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
from pathlib import Path
from figures import main as generate_figures
from audit import serial
from setup_fonts import verify

SYSTEM=Path(__file__).resolve().parent
REPO=SYSTEM.parent
BUILD=SYSTEM/"build"

def run(args,cwd=None,env=None):
    p=subprocess.run([str(x) for x in args],cwd=cwd,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding="utf-8",errors="replace")
    if p.returncode:
        raise RuntimeError(f"Command failed ({p.returncode}): {' '.join(map(str,args))}\n{p.stdout[-14000:]}")
    return p.stdout

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def compile_doc(src,name,fallback=False,onecolumn=False):
    """Compile from a temporary wrapper in the source directory without changing the manuscript."""
    out=BUILD/"tex"/name
    out.mkdir(parents=True,exist_ok=True)
    env=os.environ.copy()
    cache=BUILD/"font-cache"
    cache.mkdir(parents=True,exist_ok=True)
    env["TEXMFCACHE"]=str(cache)
    env["TEXINPUTS"]=str(SYSTEM)+os.pathsep+env.get("TEXINPUTS","")
    env["SOURCE_DATE_EPOCH"]="1797984000"
    env["FORCE_SOURCE_DATE"]="1"
    wrapper=src.parent/f".meister-{name}.tex"
    text=src.read_text(encoding="utf-8")
    # Resolve the shared root absolutely so luaotfload never caches different relative paths.
    text=re.sub(r"\\newcommand\{\\MeisterRoot\}\{[^}]*\}",lambda _: r"\newcommand{\MeisterRoot}{"+SYSTEM.as_posix()+"}",text,count=1)
    if fallback:
        text=text.replace(r"\usepackage{meister-paper}",r"\usepackage[fallback]{meister-paper}")
    if onecolumn:
        text=text.replace("[11pt,a4paper,twocolumn]","[11pt,a4paper]")
    wrapper.write_text(text,encoding="utf-8")
    try:
        log=run(["latexmk","-lualatex","-interaction=nonstopmode","-halt-on-error","-file-line-error",
                 f"-outdir={out}",f"-jobname={name}",wrapper.name],cwd=src.parent,env=env)
        (out/"latexmk.stdout.txt").write_text(log,encoding="utf-8")
    finally:
        wrapper.unlink(missing_ok=True)
    target=BUILD/"pdf"/f"{name}.pdf"
    target.parent.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(out/f"{name}.pdf",target)
    return target,out/f"{name}.log"

def inspect(pdf,log,fallback=False):
    name=pdf.stem
    qa=BUILD/"qa";qa.mkdir(exist_ok=True)
    info=run(["pdfinfo",pdf])
    fonts=run(["pdffonts",pdf])
    extracted=run(["pdftotext","-layout",pdf,"-"])
    for suffix,data in (("info",info),("fonts",fonts),("text",extracted)):
        (qa/f"{name}-{suffix}.txt").write_text(data,encoding="utf-8")
    try:
        links=run(["pdfinfo","-url",pdf])
    except RuntimeError as exc:
        links="Link listing unavailable in this Poppler version.\n"+str(exc)
    (qa/f"{name}-links.txt").write_text(links,encoding="utf-8")
    warnings=[l for l in log.read_text(encoding="utf-8",errors="replace").splitlines()
        if re.search(r"Overfull|Underfull|Warning:|Missing character|undefined",l,re.I)]
    (qa/f"{name}-warnings.txt").write_text("\n".join(warnings)+"\n",encoding="utf-8")
    problems=[l for l in warnings if re.search(r"Missing character|undefined references|Citation .* undefined|Reference .* undefined",l,re.I)]
    if problems:
        raise RuntimeError(f"{name}: unresolved glyphs or references: {problems}")
    fontrows=fonts.splitlines()[2:]
    if not fontrows or any("Type 3" in l or l.split()[-5]!="yes" for l in fontrows if l.strip()):
        raise RuntimeError(f"{name}: non-embedded font or Type 3 font\n{fonts}")
    if not fallback and not ("Inter" in fonts and "SourceSerif" in fonts):
        raise RuntimeError(f"{name}: unexpected font families\n{fonts}")
    if not extracted.strip() or "??" in extracted:
        raise RuntimeError(f"{name}: missing or unresolved extracted text")
    pages=int(re.search(r"^Pages:\s+(\d+)",info,re.M).group(1))
    render=BUILD/"renders"/name
    render.mkdir(parents=True,exist_ok=True)
    run(["pdftoppm","-r","130","-png",pdf,render/"page"])
    run(["pdftoppm","-r","110","-gray","-png",pdf,render/"gray"])
    return {"pdf":pdf.name,"pages":pages,"sha256":sha(pdf),"fonts":fonts,
        "warnings":warnings,"metadata":info,"link_listing":links,
        "text_chars":len(extracted),"fallback":fallback}

def prepare_logo():
    import cairosvg
    source=SYSTEM/"assets/meister-logo-horizontal.svg"
    svg=source.read_text(encoding="utf-8").replace('fill="currentColor"','fill="#191A1C"')
    cairosvg.svg2pdf(bytestring=svg.encode("utf-8"),write_to=str(SYSTEM/"assets/meister-logo-horizontal.pdf"))
    return sha(source)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--fallback",action="store_true",help="Explicit noncanonical review font set")
    parser.add_argument("--example-only",action="store_true")
    parser.add_argument("--repeat",action="store_true",help="Repeat clean compilation and compare extracted text and rendered pixels")
    args=parser.parse_args()
    BUILD.mkdir(exist_ok=True)
    # This epoch is a deterministic build timestamp, not a publication claim.
    os.environ["SOURCE_DATE_EPOCH"]="1797984000"
    os.environ["FORCE_SOURCE_DATE"]="1"
    os.environ["MPLBACKEND"]="Agg"
    lock=None if args.fallback else verify()
    logo=prepare_logo()
    report=generate_figures(BUILD/"figures",args.fallback,args.example_only)
    qa=BUILD/"qa";qa.mkdir(exist_ok=True)
    if report:
        (qa/"data-audit.json").write_text(json.dumps(report,default=serial,indent=2)+"\n",encoding="utf-8")
    docs=[(SYSTEM/"examples/reference.tex","MEISTER-Reference",False),(SYSTEM/"examples/reference.tex","MEISTER-Reference-Single-Column",True)]
    if not args.example_only:
        docs=[(REPO/"paper/main.tex","MEISTER-Paper-01",False),(REPO/"paper-02/main.tex","MEISTER-Paper-02",False)]+docs
    results=[]
    for src,name,onecolumn in docs:
        pdf,log=compile_doc(src,name,args.fallback,onecolumn)
        result=inspect(pdf,log,args.fallback)
        if args.repeat:
            before=(qa/f"{name}-text.txt").read_bytes()
            hashes={p.name:sha(p) for p in (BUILD/"renders"/name).glob("page-*.png")}
            first=sha(pdf)
            shutil.rmtree(BUILD/"tex"/name)
            pdf,log=compile_doc(src,name,args.fallback,onecolumn)
            repeated=inspect(pdf,log,args.fallback)
            after={p.name:sha(p) for p in (BUILD/"renders"/name).glob("page-*.png")}
            repeated["repeat"]={"binary_identical":first==sha(pdf),
                "text_identical":before==(qa/f"{name}-text.txt").read_bytes(),
                "color_renders_identical":hashes==after}
            if not all(repeated["repeat"][k] for k in ("text_identical","color_renders_identical")):
                raise RuntimeError(f"{name}: build reproducibility failed")
            result=repeated
        results.append(result)
        print(f"{name}: {result['pages']} pages, embedded fonts, {len(result['warnings'])} final-log warning lines")
    versions={}
    for command in ("lualatex","latexmk","pdfinfo"):
        try:versions[command]=run([command,"--version"]).splitlines()[0]
        except RuntimeError:versions[command]="version unavailable"
    import matplotlib, numpy, cairosvg
    versions.update(matplotlib=matplotlib.__version__,numpy=numpy.__version__,cairosvg=cairosvg.__version__)
    summary={"system":"1.0.0","fallback":args.fallback,"font_lock":lock,"logo_sha256":logo,"versions":versions,"documents":results}
    (qa/"build-report.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
    print("Build and automated QA completed. Visual review remains a separate step.")

if __name__=="__main__":
    main()
