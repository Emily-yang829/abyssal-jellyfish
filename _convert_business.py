import csv, re, os, collections

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")

# rank -> 知识库业务分类（水母铃铛列标题），按用户知识库目录体系区分
rank_stage = {
    1: "10-客户与市场", 2: "00-总览", 3: "20-产品与技术", 4: "00-总览",
    5: "40-开发信与话术", 6: "90-原料区", 7: "99-模拟测试区", 8: "30-报价与订单",
    9: "30-报价与订单", 10: "50-经营分析", 11: "60-方法与SOP", 12: "2027经营计划",
    13: "BD开发信",
}
# 分类简称（铃铛显示名）
rank_short = {
    1: "客户", 2: "总览", 3: "产品", 4: "总览",
    5: "话术", 6: "原料", 7: "测试", 8: "报价",
    9: "报价", 10: "经营", 11: "方法", 12: "计划",
    13: "开发信",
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
