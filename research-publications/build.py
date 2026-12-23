"""Offline study adapter; shared publication engine has no research dependencies."""
import argparse
import json
import os
import sys
from pathlib import Path
from audit import serial
from figures import main as generate_figures
ROOT=Path(__file__).resolve().parents[1]
SYSTEM=ROOT/"meister-publications"
sys.path.insert(0,str(SYSTEM))
# Import by explicit path: this adapter is also named build.py.
from importlib.util import spec_from_file_location,module_from_spec
spec=spec_from_file_location("meister_engine", SYSTEM/"build.py")
engine=module_from_spec(spec)
spec.loader.exec_module(engine)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repeat",action="store_true")
    p.add_argument("--fallback",action="store_true")
    p.add_argument("--epoch",type=int,default=1797984000)
    args=p.parse_args()
    os.environ["SOURCE_DATE_EPOCH"]=str(args.epoch)
    report=generate_figures(ROOT/"research-publications/build/figures",args.fallback)
    qa=SYSTEM/"build/qa";qa.mkdir(parents=True,exist_ok=True)
    (qa/"data-audit.json").write_text(json.dumps(report,default=serial,indent=2)+"\n",encoding="utf-8")
    engine.build_documents([(ROOT/"paper/main.tex","MEISTER-Paper-01",False),
                            (ROOT/"paper-02/main.tex","MEISTER-Paper-02",False)],args.fallback,args.repeat,args.epoch)

if __name__=="__main__":
    main()
