"""Rebuild vector result plots using the poster's Times text and math fonts."""
from pathlib import Path
import csv
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parents[1]
ROWS = list(csv.DictReader((ROOT / "data/main_results.csv").open()))
DATASETS = ["CIFAR-100", "TinyImageNet", "ImageNet-Subset"]
TASKS = [10, 20, 50, 100]
COLORS = {"CIRCLE": "#007F7A", "EFC++": "#26323D", "AdaGauss": "#677582", "Other": "#9DA7AF"}
plt.rcParams.update({
    "text.usetex": True, "font.family": "serif", "font.serif": ["Times"],
    "text.latex.preamble": r"\usepackage{newtxtext,newtxmath}",
    "font.size": 22, "axes.titlesize": 25, "axes.labelsize": 21,
    "xtick.labelsize": 20, "ytick.labelsize": 20,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": "#AAB6C2", "axes.labelcolor": "#26323D",
    "text.color": "#26323D", "xtick.color": "#26323D", "ytick.color": "#26323D",
    "pdf.fonttype": 42, "ps.fonttype": 42,
})
out = ROOT / "assets/generated"
out.mkdir(parents=True, exist_ok=True)
fig, axes = plt.subplots(3, 1, figsize=(9.0, 7.1), sharex=True, sharey=True)
fig.subplots_adjust(left=.12, right=.985, bottom=.12, top=.82, hspace=.50)
gains = {}
for ax, dataset in zip(axes, DATASETS):
    data = {(r["method"], int(r["tasks"])): r for r in ROWS if r["dataset"] == dataset}
    methods = sorted({m for m, _ in data})
    others = [m for m in methods if m not in ("CIRCLE", "EFC++", "AdaGauss")]
    assert len(others) == 8
    ys = [max(float(data[m, t]["mean_accuracy"]) for m in others) for t in TASKS]
    ax.plot(TASKS, ys, color=COLORS["Other"], ls="--", marker="D", ms=6, lw=2.4, zorder=2)
    for method, marker, width, style in [("AdaGauss", "s", 2.4, ":"), ("EFC++", "^", 2.4, "-"), ("CIRCLE", "o", 3.5, "-")]:
        means = [float(data[method, t]["mean_accuracy"]) for t in TASKS]
        sds = [float(data[method, t]["std_accuracy"]) for t in TASKS]
        ax.fill_between(TASKS, [m-s for m,s in zip(means,sds)], [m+s for m,s in zip(means,sds)], color=COLORS[method], alpha=.12, linewidth=0)
        ax.plot(TASKS, means, color=COLORS[method], marker=marker, ms=7, lw=width, ls=style, zorder=4 if method == "CIRCLE" else 3)
    circle = float(data["CIRCLE", 100]["mean_accuracy"])
    baseline = max(float(data[m, 100]["mean_accuracy"]) for m in methods if m != "CIRCLE")
    gain = circle - baseline
    gains[dataset] = {"circle": circle, "strongest_baseline": baseline, "difference_pp": round(gain, 2)}
    ax.set_title(dataset, loc="left", fontweight="bold", fontsize=19, pad=7)
    ax.set_title(r"\textbf{+%.1f pp}" % gain, loc="right", color="#26323D", fontsize=19, pad=7)
    ax.set_xticks(TASKS)
    ax.set_xlim(6, 105)
    ax.set_ylim(10, 72)
    ax.set_yticks([20, 60])
    ax.tick_params(axis="both", labelsize=17)
    ax.grid(axis="y", color="#E0E7E8", linewidth=1)
    ax.set_axisbelow(True)
axes[1].set_ylabel(r"Mean incremental accuracy (\%)", labelpad=9, fontsize=18)
axes[-1].set_xlabel(r"Number of tasks, $T$", labelpad=5, fontsize=18)
legend = [Line2D([0],[0], color=COLORS[m], marker=marker, lw=lw, ms=7, ls=style, label=label)
          for m, marker, lw, style, label in [("CIRCLE","o",3.5,"-","CIRCLE"),("EFC++","^",2.4,"-","EFC++"),("AdaGauss","s",2.4,":","AdaGauss"),("Other","D",2.4,"--","Best of other 8")]]
fig.legend(handles=legend, loc="upper center", bbox_to_anchor=(.55,1.01), frameon=False, ncol=2, fontsize=16, handlelength=1.7, columnspacing=1.5, labelspacing=.45)
fig.savefig(out / "task_horizons.pdf", facecolor="white")
fig.savefig(out / "task_horizons.png", dpi=130, facecolor="white")
plt.close(fig)
(ROOT / "data/derived_highlights.json").write_text(json.dumps(gains, indent=2)+"\n")

# All timing bars use a common linear 0--400 minute scale.
times = list(csv.DictReader((ROOT / "data/training_times.csv").open()))
lines = ["% Table 2; all nine bars share one linear time scale."]
for i, row in enumerate(times):
    y = 43.0 - 5.2*i
    c, b, t = (float(row[k]) for k in ["circle_minutes","competitor_minutes","trained_minutes"])
    lines.append(r"\node[anchor=north west,inner sep=0pt,text=ink] at (72.5,%.3f) {\fs{28}{34}\bfseries %s};" % (y,row["dataset"]))
    values=[("CIRCLE",c,float(row["circle_std"]),"teal"),
            (row["competitor"],b,float(row["competitor_std"]),"rulegray"),
            (row["trained_method"],t,float(row["trained_std"]),"ink!65")]
    for j,(name,value,sd,fill) in enumerate(values):
        bar_y=y-1.6-1.2*j
        right=77.75+14.0*value/400.0
        lines.append(r"\node[anchor=west,inner sep=0pt,text=ink] at (72.5,%.3f) {\fs{25}{30}%s};" % (bar_y,name))
        lines.append(r"\fill[%s] (77.75,%.3f) rectangle (%.3f,%.3f);" % (fill,bar_y-.25,right,bar_y+.25))
        lines.append(r"\node[anchor=west,inner sep=0pt,text=ink] at (%.3f,%.3f) {\fs{21}{26}%.2f $\pm$ %.2f};" % (right+.3,bar_y,value,sd))
lines.append(r"\draw[rulegray,line width=1pt] (77.75,27.6)--(91.75,27.6);")
for value in [0,200,400]:
    x=77.75+14*value/400
    lines.append(r"\draw[ink,line width=.8pt] (%.3f,27.6)--(%.3f,27.35);"%(x,x))
    label=str(value)+(" min" if value==400 else "")
    lines.append(r"\node[anchor=north,inner sep=0pt,text=ink] at (%.3f,27.1) {\fs{20}{25}%s};"%(x,label))
(out/"training_times.tex").write_text("\n".join(lines)+"\n")
print("Rebuilt task horizons and native training-time comparison; gains:",gains)


# Table 9 baseline width sweeps and Figure 2 CIRCLE feature concatenation (fixed k=8).
width_rows=list(csv.DictReader((ROOT/"data/feature_widths.csv").open()))
fig,ax=plt.subplots(figsize=(8.0,2.5))
fig.subplots_adjust(left=.10,right=.985,bottom=.29,top=.77)
for method,marker,style in [("EFC++","^","-"),("AdaGauss","s",":")]:
    values=[r for r in width_rows if r["method"]==method]
    xs=[int(r["feature_width"]) for r in values]
    ys=[float(r["mean_accuracy"]) for r in values]
    sd=[float(r["std_accuracy"]) for r in values]
    ax.errorbar(xs,ys,yerr=sd,color=COLORS[method],marker=marker,ls=style,lw=2.4,ms=6,capsize=3,label=method)
    original=next(r for r in values if r["original_width"]=="true")
    ax.scatter([int(original["feature_width"])],[float(original["mean_accuracy"])],s=190,facecolors="none",edgecolors=COLORS["EFC++"],linewidths=2.1,zorder=5)
circle_widths=list(csv.DictReader((ROOT/"data/circle_feature_widths.csv").open()))
cx=[int(r["feature_width"]) for r in circle_widths]
cy=[float(r["mean_accuracy"]) for r in circle_widths]
ax.plot(cx,cy,color=COLORS["CIRCLE"],marker="o",ms=5.5,lw=2.8,label=r"CIRCLE ($k=8$)",zorder=4)
original=next(r for r in circle_widths if r["original_width"]=="true")
ax.scatter([int(original["feature_width"])],[float(original["mean_accuracy"])],s=190,facecolors="none",edgecolors=COLORS["EFC++"],linewidths=2.1,zorder=5)
ax.set_xscale("log",base=2)
ax.set_xlim(12,20000);ax.set_ylim(28,62)
ax.set_xticks([16,64,256,1024,4096,16384]);ax.set_xticklabels(["16","64","256","1024","4096","16384"])
ax.set_yticks([30,45,60]);ax.tick_params(labelsize=16)
ax.set_xlabel("Features per head (log scale)",fontsize=17,labelpad=5)
ax.set_ylabel(r"Accuracy (\%)",fontsize=17,labelpad=6)
ax.grid(axis="y",color="#E0E7E8",linewidth=1);ax.set_axisbelow(True)
handles,labels=ax.get_legend_handles_labels()
order=sorted(range(len(labels)),key=lambda i: 0 if labels[i].startswith("CIRCLE") else 1 if labels[i]=="EFC++" else 2)
handles=[handles[i] for i in order];labels=[labels[i] for i in order]
handles.append(Line2D([0],[0],marker="o",color=COLORS["EFC++"],ls="none",mfc="none",mew=2,ms=10));labels.append("Original width")
fig.legend(handles,labels,loc="upper center",bbox_to_anchor=(.55,1.03),ncol=2,frameon=False,fontsize=15,handlelength=1.6,columnspacing=1.4)
fig.savefig(out/"feature_widths.pdf",facecolor="white")
fig.savefig(out/"feature_widths.png",dpi=160,facecolor="white")
plt.close(fig)


# Controlled component comparisons from Tables 3 and 6, all variants retained.
component_rows=list(csv.DictReader((ROOT/"data/component_ablations.csv").open()))
EXTRACTOR_LABELS={"Random ResNet-18 (BN)":"Random ResNet-18 (BN)","Random ResNet-18 (LN)":"Random ResNet-18 (LN)","Random VGG-13":"Random VGG-13","Patch-RNN":"Patch-RNN","Conv + Patch-RNN":"Conv+Patch-RNN","Scattering transform":"Scattering","BiRC2D (CIRCLE)":"BiRC2D (CIRCLE)"}
HEAD_LABELS={"Euclidean NCM":"Euclidean NCM","Cosine NCM":"Cosine NCM","Ridge RLS":"Ridge RLS","Diagonal LDA":"Diagonal LDA","FeCAM Mahalanobis":"FeCAM-Maha.","QDA (class-spec. cov)":"QDA","SLDA (CIRCLE)":"SLDA (CIRCLE)"}
for kind,labels,y,filename in [("extractor",EXTRACTOR_LABELS,71.7,"extractor_ablation"),("head",HEAD_LABELS,56.6,"head_ablation")]:
    lines=[r"% All seven variants, mean incremental accuracy and sample SD.",
           r"\node[anchor=north west,inner sep=0pt,text=ink] at (105.45,%.1f) {"%y,
           r"\fs{23}{30}\renewcommand{\arraystretch}{1.07}",
           r"\begin{tabular}{@{}p{10.5cm}@{}*{3}{>{\raggedleft\arraybackslash}p{6.933333cm}@{}}}",
           r"\toprule",
           r"\textbf{Method} & {\fs{22}{28}\textbf{CIFAR-100}} & {\fs{22}{28}\textbf{TinyImageNet}} & {\fs{22}{28}\textbf{ImgNet-Subset}} \\",
           r"\midrule"]
    for variant,label in labels.items():
        values=[]
        for dataset in DATASETS:
            row=next(r for r in component_rows if r["component"]==kind and r["variant"]==variant and r["dataset"]==dataset)
            value=row["mean_accuracy"]+r"\pm"+row["std_accuracy"]
            values.append(r"$\boldsymbol{%s}$"%value if "CIRCLE" in variant else "$"+value+"$")
        if "CIRCLE" in variant:
            lines.append(r"\midrule")
            label=r"\textbf{%s}"%label
        lines.append(label+" & "+" & ".join(values)+r" \\")
    lines.extend([r"\bottomrule",r"\end{tabular}",r"};"])
    (out/(filename+".tex")).write_text("\n".join(lines)+"\n")

budget=list(csv.DictReader((ROOT/"data/grouping_budget.csv").open()))
fig,ax=plt.subplots(figsize=(8.2,2.5))
fig.subplots_adjust(left=.28,right=.99,top=.96,bottom=.34)
for j,r in enumerate(budget):
    mean,sd=float(r["mean_accuracy"]),float(r["std_accuracy"])
    ax.barh(j,mean,height=.52,color=COLORS["CIRCLE"] if j==0 else COLORS["Other"],edgecolor="none")
    ax.errorbar(mean,j,xerr=sd,fmt="none",ecolor=COLORS["EFC++"],capsize=3,lw=1.2)
    ax.text(mean+1.8,j,r"%.2f $\pm$ %.2f"%(mean,sd),va="center",fontsize=15.5)
ax.set_xlabel(r"Mean incremental accuracy (\%)",fontsize=14,labelpad=3)
ax.set_xlim(0,73);ax.set_ylim(2.5,-.5);ax.set_xticks([0,30,60]);ax.tick_params(axis="x",labelsize=13)
ax.set_yticks(range(3));ax.set_yticklabels([r"$m=%s,\ k=%s$"%(r["feature_ensemble"],r["prediction_heads"]) for r in budget],fontsize=16)
ax.spines["left"].set_visible(False);ax.tick_params(axis="y",length=0)
fig.savefig(out/"grouping_budget.pdf",facecolor="white")
fig.savefig(out/"grouping_budget.png",dpi=160,facecolor="white")
plt.close(fig)
