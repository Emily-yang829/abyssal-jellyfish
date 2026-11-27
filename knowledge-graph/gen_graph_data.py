# -*- coding: utf-8 -*-
"""只读扫描知识库，生成力导向网络图谱数据 graph-data.js（window.GRAPH_DATA）。"""
import os, json, random

BASE = r"E:/WorkBuddy/知识库"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "graph-data.js")
random.seed(20261127)

# 顶层目录 -> (分类组, 显示名, 是否核心)
# group: 0=灰(辅助/归档) 1=青(客户/开发信-核心业务) 2=绿(产品/技术/方法) 3=黄(报价/经营/计划)
CATEGORY = {
    "00-总览":        (0, "总览"),
    "00-原件":        (0, "原件"),
    "_索引":          (0, "索引"),
    "_收件箱":        (0, "收件箱"),
    "99-模拟测试区":  (0, "模拟测试区"),
    "10-客户与市场":  (1, "客户与市场"),
    "40-开发信与话术": (1, "开发信与话术"),
    "BD开发信":       (1, "BD开发信"),
    "市场调研":       (1, "市场调研"),
    "20-产品与技术":  (2, "产品与技术"),
    "60-方法与SOP":   (2, "方法与SOP"),
    "双金属专题":     (2, "双金属专题"),
    "人才能力模型":   (2, "人才能力模型"),
    "30-报价与订单":  (3, "报价与订单"),
    "50-经营分析":    (3, "经营分析"),
    "2027经营计划":   (3, "2027经营计划"),
    "会议记录":       (3, "会议记录"),
    "个人事务":       (3, "个人事务"),
}

# 每目录最多取多少文件节点
CAP = {
    "99-模拟测试区": 90, "_索引": 70, "_收件箱": 55, "40-开发信与话术": 70,
    "2027经营计划": 55, "00-原件": 40, "00-总览": 30,
}
DEFAULT_CAP = 40

SKIP_NAMES = ("build.py", "_tmp_build.py", "_sheet4.py", "_v2任务单全文.txt", "all_customers.json")
VALID_EXT = (".md", ".docx", ".html", ".xlsx", ".xls", ".pdf", ".png", ".json", ".txt", ".csv", ".pptx")


def clean_label(name):
    label = os.path.splitext(name)[0]
    # 去掉 KB 编号前缀
    if label.startswith("KB-"):
        parts = label.split("_", 1)
        if len(parts) == 2:
            label = parts[1]
    return label[:22]


nodes = []
links = []
hub_by_dir = {}

for dname, (group, disp) in CATEGORY.items():
    dpath = os.path.join(BASE, dname)
    if not os.path.isdir(dpath):
        continue
    files = []
    for root, dirs, fnames in os.walk(dpath):
        dirs[:] = [x for x in dirs if not x.startswith(".")]
        for fn in fnames:
            if fn.startswith(".") or fn in SKIP_NAMES:
                continue
            if not fn.lower().endswith(VALID_EXT):
                continue
            files.append(os.path.join(root, fn))
    random.shuffle(files)
    cap = CAP.get(dname, DEFAULT_CAP)
    files = files[:cap]

    # 枢纽节点
    hub_idx = len(nodes)
    nodes.append({"id": hub_idx, "label": disp, "group": group, "size": 15 + min(9, len(files) // 5), "hub": 1})
    hub_by_dir[dname] = hub_idx

    # 文件子节点
    child_idxs = []
    for fp in files:
        idx = len(nodes)
        nodes.append({"id": idx, "label": clean_label(os.path.basename(fp)), "group": group,
                      "size": random.uniform(2.4, 4.6), "hub": 0})
        child_idxs.append(idx)
        links.append({"source": hub_idx, "target": idx})

    # 同目录内相邻文件连少量线，形成网状（每个节点连 1~2 个邻居）
    for i in range(len(child_idxs)):
        for _ in range(random.randint(1, 2)):
            j = random.randint(0, len(child_idxs) - 1)
            if i != j:
                links.append({"source": child_idxs[i], "target": child_idxs[j]})

# 枢纽之间连少量线，形成整体网络
hub_idxs = list(hub_by_dir.values())
for i, a in enumerate(hub_idxs):
    for b in random.sample(hub_idxs, min(4, len(hub_idxs))):
        if a != b:
            links.append({"source": a, "target": b})

data = {"nodes": nodes, "links": links}
with open(OUT, "w", encoding="utf-8") as f:
    f.write("window.GRAPH_DATA = ")
    json.dump(data, f, ensure_ascii=False, separators=(",", ":"))
    f.write(";\n")

group_count = {}
for n in nodes:
    group_count[n["group"]] = group_count.get(n["group"], 0) + 1
print("nodes=%d links=%d groups=%s" % (len(nodes), len(links), group_count))
print("hubs=%d" % len(hub_idxs))
print("written:", OUT)
