import csv, re, os, collections

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

# rank -> 企业项目阶段（水母铃铛列标题）
rank_stage = {
    1: "需求对接", 2: "需求对接", 3: "方案设计", 4: "方案评审",
    5: "打样试制", 6: "打样试制", 7: "小批试产", 8: "试产验证",
    9: "量产导入", 10: "量产导入", 11: "批量交付", 12: "客户验收",
    13: "迭代升级",
}
# 阶段简称（铃铛显示名）
rank_short = {
    1: "需求", 2: "需求", 3: "方案", 4: "评审",
    5: "打样", 6: "打样", 7: "试产", 8: "验证",
    9: "量产", 10: "量产", 11: "交付", 12: "验收",
    13: "升级",
}

def pat(p):
    m = re.match(r"^EOC(\d+)$", p or "")
    return "示例客户-%03d" % int(m.group(1)) if m else p

def read_tsv(name):
    with open(os.path.join(DATA, name), encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t"))

def write_tsv(name, rows, fields):
    with open(os.path.join(DATA, name), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

# ranks
ranks = read_tsv("ranks.tsv")
for r in ranks:
    r["title"] = rank_stage.get(int(r["rank"]), r["title"])
write_tsv("ranks.tsv", ranks, ["rank", "title"])

# samples
samples = read_tsv("samples.tsv")
counter = collections.Counter()
for r in samples:
    key = (r["patient"], r["rank"])
    counter[key] += 1
    r["displayName"] = rank_short.get(int(r["rank"]), "节点") + str(counter[key])
    r["patient"] = pat(r["patient"])
write_tsv("samples.tsv", samples, ["sample", "displayName", "rank", "parent", "patient"])

# phylogeny
phy = read_tsv("phylogeny.tsv")
for r in phy:
    r["patient"] = pat(r["patient"])
write_tsv("phylogeny.tsv", phy, ["subclone", "parent", "color", "branchLength", "patient"])

# compositions
comp = read_tsv("compositions.tsv")
for r in comp:
    r["patient"] = pat(r["patient"])
write_tsv("compositions.tsv", comp, ["sample", "subclone", "clonalPrevalence", "patient"])

print("OK ranks=%d samples=%d phy=%d comp=%d" % (len(ranks), len(samples), len(phy), len(comp)))
