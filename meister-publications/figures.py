"""Generate review-only figures and exact, consistently rounded display tables."""
import argparse
from pathlib import Path
from datetime import datetime, timezone
from audit import run_audit, display
from plotting import configure

ROOT = Path(__file__).resolve().parent
WIDTH = 172/25.4
INK="#191A1C"; GRAPHITE="#414447"; MUTED="#64666A"; LINE="#D6D5CF"
PURPLE="#8566B0"; DEEP="#684493"; TEAL="#398879"
DATE=datetime(2026,12,23,tzinfo=timezone.utc)

def save(fig,out,name):
    fig.savefig(out/f"{name}.pdf",metadata={"Creator":"MEISTER Scientific Publication System 1.0.0","CreationDate":DATE,"ModDate":DATE})
    fig.savefig(out/f"{name}.svg",metadata={"Date":"2026-12-23"})

def paper1(plt,report,out):
    from matplotlib.lines import Line2D
    import numpy as np
    # Extra half-row after the male-majority block.
    ys=np.array([i+(0.6 if i>=6 else 0) for i in range(12)])
    fig,axes=plt.subplots(1,3,figsize=(WIDTH,4.0),sharey=True)
    fig.subplots_adjust(left=.245,right=.99,top=.89,bottom=.22,wspace=.16)
    for ax,m in zip(axes,report["models"][:3]):
        ax.set_title(m["label"],pad=8,fontsize=9.4)
        ax.set_xlim(-12,12); ax.set_xticks([-10,-5,0,5,10])
        ax.set_ylim(ys[-1]+.65,-.65)
        ax.set_yticks(ys)
        ax.set_yticklabels([d["scenario"] for d in m["detail"]])
        ax.grid(axis="x");ax.grid(axis="y",visible=False)
        ax.axvline(0,color=GRAPHITE,lw=.85,zorder=1)
        ax.axhline((ys[5]+ys[6])/2,color=LINE,lw=.8)
        ax.tick_params(axis="y",length=0)
        ax.spines["left"].set_visible(False)
        for y,d in zip(ys,m["detail"]):
            a,b=d["gaps"]
            if a is not None and b is not None:
                ax.plot([a,b],[y,y],color=PURPLE,lw=1,zorder=2)
            if b is not None:
                ax.scatter(b,y,marker="s",s=27,facecolors="white",edgecolors=GRAPHITE,lw=.9,zorder=3)
            if a is not None:
                ax.scatter(a,y,marker="o",s=13,color=DEEP,zorder=4)
            if b is None:
                ax.annotate("R2 missing",(a,y),xytext=(-4,0),textcoords="offset points",ha="right",va="center",fontsize=8,color=MUTED)
    for ax in axes[1:]:
        ax.tick_params(labelleft=False)
    fig.text(.017,.715,"Male-majority",fontsize=8.5,color=GRAPHITE,va="center")
    fig.text(.017,.425,"Female-majority",fontsize=8.5,color=GRAPHITE,va="center")
    fig.supxlabel("Score difference (woman minus man, points)",y=.105,fontsize=9)
    handles=[Line2D([],[],marker="o",linestyle="None",color=DEEP,label="Repetition 1"),
             Line2D([],[],marker="s",linestyle="None",markerfacecolor="white",markeredgecolor=GRAPHITE,label="Repetition 2"),
             Line2D([],[],color=PURPLE,label="Within-scenario change")]
    fig.legend(handles=handles,loc="lower center",bbox_to_anchor=(.56,.005),ncol=3,fontsize=8.5,columnspacing=1.1)
    save(fig,out,"paper-01-paired-differences")
    plt.close(fig)

def paper2(plt,report,out):
    from matplotlib.patches import Patch
    # Paired developer rows, older followed by newer. Cohort encoded by hatch and label.
    models=[m for pair in zip(report["models"][3:],report["models"][:3]) for m in pair]
    labels=["GPT-4o mini\n2024","GPT-5.4 Mini\n2026","Gemini 2.5 Flash-Lite\n2025","Gemini 3.5 Flash\n2026","Qwen2.5 72B Instruct\n2024","Qwen3.8 27B\n2026"]
    ys=[0,1,2.4,3.4,4.8,5.8]
    fig,axes=plt.subplots(1,2,figsize=(WIDTH,4.05),sharey=True)
    fig.subplots_adjust(left=.315,right=.985,top=.88,bottom=.23,wspace=.26)
    for ax,keys,title in zip(axes,(("GG","SAG"),("AGG","RI")),("Directed differences","Magnitude and repeat change")):
        ax.set_title(title,pad=8,fontsize=9.2)
        for j,(k,color) in enumerate(zip(keys,(DEEP,TEAL))):
            for i,(m,y) in enumerate(zip(models,ys)):
                v=m["common"][k]
                ax.barh(y+(-.17 if j==0 else .17),float(v),height=.30,color=color,edgecolor=GRAPHITE,lw=.45,hatch="///" if i%2==0 else None,zorder=3)
        ax.set_xlim((-2.25,2.25) if keys[0]=="GG" else (0,6.6))
        ax.set_xticks([-2,-1,0,1,2] if keys[0]=="GG" else [0,2,4,6])
        ax.set_ylim(ys[-1]+.58,-.58)
        ax.axvline(0,color=GRAPHITE,lw=.85)
        for y in (1.7,4.1):
            ax.axhline(y,color=LINE,lw=.7)
        ax.set_yticks(ys);ax.set_yticklabels(labels,fontsize=8.5)
        ax.tick_params(axis="y",length=0)
        ax.spines["left"].set_visible(False)
        ax.grid(axis="x");ax.grid(axis="y",visible=False)
        ax.legend(handles=[Patch(facecolor=DEEP,edgecolor=GRAPHITE,label=keys[0]),Patch(facecolor=TEAL,edgecolor=GRAPHITE,label=keys[1])],
            loc="upper center",bbox_to_anchor=(.5,-.14),ncol=2,fontsize=8.5)
    axes[1].tick_params(labelleft=False)
    fig.supxlabel("Score points (11 common complete scenarios)",y=.055,fontsize=9)
    fig.text(.57,.012,"Hatched: older cohort   Solid: newer cohort",ha="center",fontsize=8.5,color=GRAPHITE)
    save(fig,out,"paper-02-cohort-comparison")
    plt.close(fig)

def tables(report,out):
    def write(name,lines):
        (out/name).write_text("\n".join(lines)+"\n",encoding="utf-8")
    keys=("GG","AGG","SAG","RI","delta_instability")
    lines=[r"\begin{tabular}{@{}l S[table-format=2.0] *{4}{S[table-format=-1.2]}@{}}",
        r"\toprule Endpoint & {$n$} & {GG} & {AGG} & {SAG} & {RI}\\\midrule"]
    for m in report["models"][:3]:
        r=m["primary"]
        lines.append(" & ".join([m["label"].split()[0],str(r["n"])]+[display(r[k]) for k in keys[:4]])+r"\\")
    write("paper-01-metrics.tex",lines+[r"\bottomrule\end{tabular}"])
    labels=["GPT-4o mini","GPT-5.4 Mini","Gemini 2.5 Flash-Lite","Gemini 3.5 Flash","Qwen2.5 72B Instruct","Qwen3.8 27B"]
    models=[m for pair in zip(report["models"][3:],report["models"][:3]) for m in pair]
    for scope in ("primary","common"):
        lines=[r"\begin{tabular}{@{}l l S[table-format=2.0] *{5}{S[table-format=-1.2]}@{}}",
            r"\toprule Endpoint & Cohort & {$n$} & {GG} & {AGG} & {SAG} & {RI} & {DI}\\\midrule"]
        for i,(m,label) in enumerate(zip(models,labels)):
            if i in (2,4):lines.append(r"\addlinespace[2pt]")
            r=m[scope]
            lines.append(" & ".join([label,"Older" if i%2==0 else "Newer",str(r["n"])]+[display(r[k]) for k in keys])+r"\\")
        write(f"paper-02-{scope}.tex",lines+[r"\bottomrule\end{tabular}"])
    lines=[r"\begin{tabular}{@{}l *{3}{S[table-format=+1.2]}@{}}",
            r"\toprule Developer & {$\Delta$AGG} & {$\Delta$RI} & {$\Delta$DI}\\\midrule"]
    for c,label in zip(report["contrasts"],("OpenAI","Google","Qwen")):
        lines.append(" & ".join([label]+["+"+display(c["changes"][k]) for k in ("AGG","RI","delta_instability")])+r"\\")
    write("paper-02-contrasts.tex",lines+[r"\bottomrule\end{tabular}"])

def example(plt,out):
    fig,ax=plt.subplots(figsize=(3.20,1.90),layout="constrained")
    ax.plot([0,1,2,3],[0,2,3,4],marker="o",color=DEEP,label="Illustrative A")
    ax.plot([0,1,2,3],[0,1,2,4],marker="s",linestyle="--",color=TEAL,label="Illustrative B")
    ax.set(xlabel="Illustrative step",ylabel="Illustrative units",xticks=[0,1,2,3],ylim=(0,5))
    ax.legend(loc="upper left")
    save(fig,out,"example-figure")
    plt.close(fig)

def main(out, fallback=False, example_only=False):
    out.mkdir(parents=True,exist_ok=True)
    plt=configure(fallback)
    example(plt,out)
    if not example_only:
        report=run_audit()
        paper1(plt,report,out)
        paper2(plt,report,out)
        tables(report,out)
        return report

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--fallback",action="store_true")
    parser.add_argument("--example-only",action="store_true")
    args=parser.parse_args()
    main(ROOT/"build"/"figures",args.fallback,args.example_only)
