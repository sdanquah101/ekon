"""Workstream I step 4 and Q6: tabulate the indicator audit; write the blind
sheet for coder B; draw the Q6 bar chart.

Usage: python -I scripts/13_indicator_tabulate.py
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAB = os.path.join(ROOT, "outputs", "tables")
FIG = os.path.join(ROOT, "outputs", "figures")
CATS = ["presence", "position", "authorship", "ownership", "use", "unspecified"]

corpus = pd.read_csv(os.path.join(ROOT, "clean", "indicator_corpus.csv"))
inc = corpus[corpus.included == 1]
ind = pd.read_csv(os.path.join(ROOT, "coded", "I_indicators_coderA.csv"), dtype=str, keep_default_na=False)
obj = pd.read_csv(os.path.join(ROOT, "coded", "I_objectives_coderA.csv"), dtype=str, keep_default_na=False)
meta = inc[["document_id", "level", "jurisdiction", "doc_type", "year"]]
ind = ind.merge(meta, on="document_id", how="left")
obj = obj.merge(meta, on="document_id", how="left")
assert ind.level.notna().all() and obj.level.notna().all(), "coded row for a document not in the corpus"
ind["measure"] = ind.indicator_type.map(lambda t: "baseline statistic" if t == "baseline_statistic" else "indicator or target")

# 1. counts by level x category
rows = []
for name, df in [("indicators and targets", ind[ind.measure == "indicator or target"]),
                 ("baseline statistics", ind[ind.measure == "baseline statistic"]),
                 ("aims and actions", obj)]:
    t = pd.crosstab(df.level, pd.Categorical(df.category, CATS), dropna=False)
    t["total"] = t.sum(axis=1)
    t.loc["all"] = t.sum()
    t.insert(0, "unit", name)
    rows.append(t.reset_index())
pd.concat(rows).to_csv(os.path.join(TAB, "q6_counts_by_level.csv"), index=False)

# 2. per document
def per_doc(df, prefix):
    t = pd.crosstab(df.document_id, pd.Categorical(df.category, CATS), dropna=False)
    t.columns = [f"{prefix}_{c}" for c in t.columns]
    return t

d = inc.set_index("document_id")[["level", "jurisdiction", "doc_type", "year", "status"]]
d = d.join(per_doc(ind[ind.measure == "indicator or target"], "ind")).join(
    per_doc(ind[ind.measure == "baseline statistic"], "base")).join(per_doc(obj, "aim")).fillna(0)
for p in ["ind", "base", "aim"]:
    d[f"{p}_total"] = d[[c for c in d.columns if c.startswith(p + "_")]].sum(axis=1)
d.reset_index().to_csv(os.path.join(TAB, "q6_by_document.csv"), index=False)

# 3. headline facts
facts = {
    "documents_in_audit": len(inc),
    "documents_with_any_gender_STI_indicator_or_target": int((d.ind_total > 0).sum()),
    "documents_with_any_gender_STI_aim": int((d.aim_total > 0).sum()),
    "documents_with_nothing": int(((d.ind_total + d.base_total + d.aim_total) == 0).sum()),
    "indicators_and_targets": int(d.ind_total.sum()),
    "of_which_authorship": int(d.ind_authorship.sum()),
    "of_which_ownership": int(d.ind_ownership.sum()),
    "aims": int(d.aim_total.sum()),
    "aims_authorship": int(d.aim_authorship.sum()),
    "aims_ownership": int(d.aim_ownership.sum()),
}
pd.Series(facts).to_csv(os.path.join(TAB, "q6_headline.csv"), header=["value"])
print(pd.Series(facts).to_string())

# 4. blind sheet for coder B (texts only, shuffled, same ids)
blind_i = ind[["indicator_id", "document_id", "page", "indicator_text"]].sample(frac=1, random_state=7)
for c in ["meets_measurable", "meets_gender", "meets_sti", "indicator_type", "category", "secondary_category", "notes"]:
    blind_i[c] = ""
blind_i.to_csv(os.path.join(ROOT, "coded", "I_indicators_coderB_blind.csv"), index=False)
blind_o = obj[["objective_id", "document_id", "page", "objective_text"]].sample(frac=1, random_state=7)
for c in ["meets_gender", "meets_sti", "category", "secondary_category", "notes"]:
    blind_o[c] = ""
blind_o.to_csv(os.path.join(ROOT, "coded", "I_objectives_coderB_blind.csv"), index=False)

# 5. figure: indicators/targets vs aims by category
INK, MUTE, GRID = "#191919", "#666666", "#e6e6e6"
A, B = "#257de0", "#f47230"
it = ind[ind.measure == "indicator or target"].category.value_counts().reindex(CATS, fill_value=0)
ai = obj.category.value_counts().reindex(CATS, fill_value=0)
fig, axes = plt.subplots(1, 2, figsize=(11, 3.6), sharey=True)
for ax, s, col, title in [(axes[0], it, A, f"Indicators and targets (n = {int(it.sum())})"),
                          (axes[1], ai, B, f"Aims and actions (n = {int(ai.sum())})")]:
    y = range(len(CATS))[::-1]
    ax.barh(list(y), s.values, color=col, height=0.6)
    for yy, v in zip(y, s.values):
        ax.text(v + max(s) * 0.02, yy, str(int(v)), va="center", fontsize=9, color=INK)
    ax.set_yticks(list(y), [c.capitalize() for c in CATS])
    ax.set_title(title, loc="left", fontsize=10, color=INK)
    ax.grid(axis="x", color=GRID)
    ax.set_axisbelow(True)
    for sp in ["top", "right"]:
        ax.spines[sp].set_visible(False)
    ax.tick_params(length=0, colors=MUTE)
fig.suptitle(f"Q6. What African STI, gender and AI policies and donor frameworks measure about women ({len(inc)} documents)",
             x=0.01, ha="left", fontsize=11, color=INK)
fig.text(0.01, 0.01, "Coder A only (Claude); second-coder agreement pending. Baseline statistics excluded from the left panel.",
         fontsize=7, color=MUTE)
fig.tight_layout(rect=(0, 0.04, 1, 0.93))
fig.savefig(os.path.join(FIG, "fig5_indicator_audit.png"), dpi=200)
