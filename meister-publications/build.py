"""Build arbitrary MEISTER manuscripts and standalone reference examples.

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
from setup_fonts import verify

SYSTEM=Path(__file__).resolve().parent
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
    env["TEXINPUTS"]=str(SYSTEM)+os.pathsep+env.get("TEXINPUTS","")
    env["FORCE_SOURCE_DATE"]="1"
    wrapper=src.parent/f".meister-{name}.tex"
    text=src.read_text(encoding="utf-8")
    # Resolve the shared root absolutely so luaotfload never caches different relative paths.
    text=re.sub(r"\\newcommand\{\\MeisterRoot\}\{[^}]*\}",lambda _: r"\newcommand{\MeisterRoot}{"+SYSTEM.as_posix()+"}",text,count=1)
    if fallback:
        text=re.sub(r"\\usepackage(?:\[([^]]*)\])?\{meister-paper\}",lambda m: r"\usepackage["+((m.group(1)+",") if m.group(1) else "")+r"fallback]{meister-paper}",text,count=1)
    if onecolumn:
        text=text.replace("[11pt,a4paper,twocolumn]","[11pt,a4paper]")
    if wrapper.exists():
        raise FileExistsError(wrapper)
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

def build_documents(docs, fallback=False, repeat=False, epoch=None):
    """Compile explicit (source path, output stem, one-column override) tuples."""
    BUILD.mkdir(exist_ok=True)
    if epoch is None:
        epoch = os.environ.get("SOURCE_DATE_EPOCH")
    if epoch is None:
        from datetime import datetime, timezone
        epoch = int(datetime.now(timezone.utc).replace(hour=0,minute=0,second=0,microsecond=0).timestamp())
    os.environ["SOURCE_DATE_EPOCH"]=str(int(epoch))
    os.environ["FORCE_SOURCE_DATE"]="1"
    os.environ["MPLBACKEND"]="Agg"
    lock=None if fallback else verify()
    logo=prepare_logo()
    qa=BUILD/"qa";qa.mkdir(exist_ok=True)
    results=[]
    names=[name for _,name,_ in docs]
    if not docs or len(set(names)) != len(names) or any(not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*",n) for n in names):
        raise ValueError("Provide unique safe output names")
    for src,name,onecolumn in docs:
        src=Path(src).resolve()
        if not src.is_file(): raise FileNotFoundError(src)
        pdf,log=compile_doc(src,name,fallback,onecolumn)
        result=inspect(pdf,log,fallback)
        if repeat:
            before=(qa/f"{name}-text.txt").read_bytes()
            hashes={p.name:sha(p) for p in (BUILD/"renders"/name).glob("page-*.png")}
            first=sha(pdf)
            shutil.rmtree(BUILD/"tex"/name)
            pdf,log=compile_doc(src,name,fallback,onecolumn)
            repeated=inspect(pdf,log,fallback)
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
    summary={"system":"1.0.0","fallback":fallback,"font_lock":lock,"logo_sha256":logo,"versions":versions,"source_date_epoch":int(epoch),"documents":results}
    (qa/"build-report.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf-8")
    print("Build and automated QA completed. Visual review remains a separate step.")
    return summary

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fallback",action="store_true")
    parser.add_argument("--repeat",action="store_true")
    parser.add_argument("--epoch",type=int,help="Explicit reproducible SOURCE_DATE_EPOCH")
    parser.add_argument("--example-only",action="store_true",help="Compatibility alias; examples are the default")
    parser.add_argument("--document",action="append",default=[],metavar="NAME=PATH",help="Build one or more caller-supplied manuscripts instead of examples")
    args=parser.parse_args()
    if args.document and args.example_only:
        parser.error("--document and --example-only cannot be combined")
    if args.document:
        docs=[]
        for spec in args.document:
            name,sep,path=spec.partition("=")
            if not sep or not path: parser.error("Use --document NAME=PATH")
            docs.append((Path(path).resolve(),name,False))
    else:
        if args.epoch is not None: os.environ["SOURCE_DATE_EPOCH"]=str(args.epoch)
        from figures import main as generate_examples
        generate_examples(BUILD/"figures",args.fallback)
        docs=[(SYSTEM/"examples/reference.tex","MEISTER-Reference",False),
              (SYSTEM/"examples/reference.tex","MEISTER-Reference-Single-Column",True),
              (SYSTEM/"examples/reference-de.tex","MEISTER-Reference-DE",False)]
    build_documents(docs,args.fallback,args.repeat,args.epoch)

if __name__=="__main__":
    main()
