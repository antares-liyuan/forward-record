#!/usr/bin/env python3
"""独立复算脚本(只用 Python 标准库): python3 verify.py
1) 账本 ledger.jsonl 的哈希链是否连续、每条 entry_hash 是否正确;
2) reveals/ 下每份公开的决策原文 + 盐, 复算 sha256 是否等于账本里当时锁定的 commit。"""
import hashlib, json, os, sys

def sha(b): return hashlib.sha256(b).hexdigest()
def canon(o): return json.dumps(o, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")

here = os.path.dirname(os.path.abspath(__file__))
led = [json.loads(x) for x in open(os.path.join(here, "ledger.jsonl"), encoding="utf-8") if x.strip()]
ok, prev, revealed = True, "0" * 64, 0
for e in led:
    if e["prev"] != prev or sha(canon({k: v for k, v in e.items() if k != "entry_hash"})) != e["entry_hash"]:
        print(f"✗ #{e['seq']} 哈希链断开"); ok = False
    prev = e["entry_hash"]
    p = os.path.join(here, "reveals", e["portfolio"], f"{e['decision_date']}.json")
    if os.path.exists(p):
        r = json.load(open(p, encoding="utf-8"))
        if sha(bytes.fromhex(r["salt"]) + canon(r["decision"])) != e["commit"]:
            print(f"✗ #{e['seq']} 公开原文与锁定承诺不一致"); ok = False
        else:
            revealed += 1
print(("✓ 全部通过" if ok else "✗ 有问题") + f": 账本 {len(led)} 条, 已公开并核对 {revealed} 条")
sys.exit(0 if ok else 1)
