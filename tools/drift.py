#!/usr/bin/env python3
"""Compare a CALM architecture with what is actually deployed. Exit 1 on drift.
Adapters: compose (compose.yaml) | terraform (`terraform show -json` output).
Nodes opt in with metadata: [{"runtime": {...}}]."""
import json, sys, argparse

def runtime(node):
    for m in node.get("metadata", []):
        if "runtime" in m: return m["runtime"]
    return None

def compose_inventory(path):
    import yaml
    d = yaml.safe_load(open(path)); nets = d.get("networks", {}) or {}
    inv = {}
    for name, s in d["services"].items():
        n = s.get("networks", [])
        n = list(n) if not isinstance(n, dict) else list(n)
        inv[name] = {
            "networks": n,
            "internal-networks": [x for x in n if (nets.get(x) or {}).get("internal", False)],
            "mounts-docker-socket": any("docker.sock" in str(v) for v in s.get("volumes", [])),
            "reaches-external-network": any(not (nets.get(x) or {}).get("internal", False) for x in n),
        }
    return inv, nets

def terraform_inventory(path):
    d = json.load(open(path)); inv = {}
    def walk(mod):
        for r in mod.get("resources", []): inv[r["address"]] = {"type": r["type"], **r["values"]}
        for c in mod.get("child_modules", []): walk(c)
    walk(d["values"]["root_module"]); return inv

def check(arch, inv, kind):
    findings = []; nodes = {n["unique-id"]: n for n in arch["nodes"]}
    key = "compose-service" if kind == "compose" else "terraform-address"
    mapped = {}
    for nid, n in nodes.items():
        rt = runtime(n)
        if not rt: continue
        res = rt.get(key)
        if res not in inv: findings.append(f"MISSING  node '{nid}' maps to {res!r}, not deployed"); continue
        mapped[nid] = res
        for k, want in rt.items():
            if k == key: continue
            if kind == "compose" and k in inv[res] and inv[res][k] != want:
                findings.append(f"DRIFT    node '{nid}': {k} is {inv[res][k]} in deployment, model says {want}")
            if kind == "terraform":
                have = inv[res].get(k)
                if have != want: findings.append(f"DRIFT    node '{nid}': {k} is {have!r} deployed, model says {want!r}")
    for res in inv:
        if res not in mapped.values(): findings.append(f"UNMODELLED  {res} is deployed but not in the architecture")
    if kind == "compose":   # every modelled connection needs a shared network
        for r in arch["relationships"]:
            c = r["relationship-type"].get("connects")
            if not c: continue
            a, b = c["source"]["node"], c["destination"]["node"]
            if a in mapped and b in mapped:
                if not set(inv[mapped[a]]["networks"]) & set(inv[mapped[b]]["networks"]):
                    findings.append(f"UNREACHABLE  '{r['unique-id']}' ({a}->{b}) but they share no network")
        # forbidden reachability: the model has no edge, yet they share a network
        edges = {(r["relationship-type"]["connects"]["source"]["node"], r["relationship-type"]["connects"]["destination"]["node"])
                 for r in arch["relationships"] if "connects" in r["relationship-type"]}
        ids = list(mapped)
        for i, a in enumerate(ids):
            for b in ids[i+1:]:
                if set(inv[mapped[a]]["internal-networks"]) & set(inv[mapped[b]]["internal-networks"]) and (a, b) not in edges and (b, a) not in edges:
                    findings.append(f"UNDOCUMENTED PATH  '{a}' and '{b}' share a network but the model has no relationship")
    return findings

if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--arch", required=True)
    p.add_argument("--compose"); p.add_argument("--terraform"); a = p.parse_args()
    arch = json.load(open(a.arch))
    inv, kind = (compose_inventory(a.compose)[0], "compose") if a.compose else (terraform_inventory(a.terraform), "terraform")
    f = check(arch, inv, kind)
    print("\n".join(f) if f else "No drift: deployment matches the architecture"); sys.exit(1 if f else 0)
