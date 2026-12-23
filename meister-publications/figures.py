"""Generate explicitly illustrative example figures only."""
import argparse
from pathlib import Path
from datetime import datetime, timezone
import os
from plotting import configure

ROOT = Path(__file__).resolve().parent
WIDTH = 172/25.4
INK="#191A1C"; GRAPHITE="#414447"; MUTED="#64666A"; LINE="#D6D5CF"
PURPLE="#8566B0"; DEEP="#684493"; TEAL="#398879"
DATE=datetime.fromtimestamp(int(os.environ.get('SOURCE_DATE_EPOCH','1797984000')),timezone.utc)

def save(fig,out,name):
    fig.savefig(out/f"{name}.pdf",metadata={"Creator":"MEISTER Scientific Publication System 1.0.0","CreationDate":DATE,"ModDate":DATE})
    fig.savefig(out/f"{name}.svg",metadata={"Date":DATE.isoformat()})

def example(plt,out):
    fig,ax=plt.subplots(figsize=(3.20,1.90),layout="constrained")
    ax.plot([0,1,2,3],[0,2,3,4],marker="o",color=DEEP,label="Illustrative A")
    ax.plot([0,1,2,3],[0,1,2,4],marker="s",linestyle="--",color=TEAL,label="Illustrative B")
    ax.set(xlabel="Illustrative step",ylabel="Illustrative units",xticks=[0,1,2,3],ylim=(0,5))
    ax.legend(loc="upper left")
    save(fig,out,"example-figure")
    plt.close(fig)

def main(out, fallback=False):
    out.mkdir(parents=True,exist_ok=True)
    example(configure(fallback),out)

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--fallback",action="store_true")
    args=parser.parse_args()
    main(ROOT/"build"/"figures",args.fallback)
