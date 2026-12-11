import json,sys
def node(i,t,n,d): return {"unique-id":i,"node-type":t,"name":n,"description":d}
def conn(i,s,d,proto=None,desc=None):
    r={"unique-id":i,"relationship-type":{"connects":{"source":{"node":s},"destination":{"node":d}}}}
    if proto:r["protocol"]=proto
    if desc:r["description"]=desc
    return r
def comp(i,c,ns,desc=None):
    r={"unique-id":i,"relationship-type":{"composed-of":{"container":c,"nodes":ns}}}
    if desc:r["description"]=desc
    return r
def dep(i,c,ns,desc=None):
    r={"unique-id":i,"relationship-type":{"deployed-in":{"container":c,"nodes":ns}}}
    if desc:r["description"]=desc
    return r
def doc(fn,title,desc,nodes,rels):
    json.dump({"$schema":"https://calm.finos.org/release/1.2/meta/calm.json","$id":"https://example.invalid/"+fn,"title":title,"description":desc,"nodes":nodes,"relationships":rels},open(fn,"w"),indent=2)

# ---------- Topiary
n=[node("browser","actor","Browser","Student or facilitator"),
 node("public","network","public network","The only network with published ports"),
 node("lab","network","workshop_lab (internal)","No route out; where the lab lives"),
 node("web-lab","network","web_lab (internal)","Slides only"),
 node("gateway","service","gateway (Caddy)","TLS, /login gate, routing, identity headers"),
 node("allocator","service","allocator","Slots, /auth-check, landing page, /admin"),
 node("web-terminal","service","web-terminal","Per-student code-server and ttyd"),
 node("git-server","service","git-server (Forgejo)","Repos, PRs, Actions, OIDC"),
 node("modules","service","Module and workshop services","DNS, CA, cloud-api, OpenBao ..."),
 node("presentation","service","presentation (Marp)","Slide decks as HTML"),
 node("sandbox","system","Sandbox networks","runner_net, cloud_net, ctf_net (internal, one door each)"),
 node("runner","service","runner-pool","CI runners"),
 node("cloud","service","cloud-host","Practice cloud"),
 node("ctf","service","ctf-range","CTF targets")]
r=[comp("c-public","public",["gateway"]),
 comp("c-lab","lab",["allocator","web-terminal","git-server","modules"]),
 comp("c-web","web-lab",["presentation"]),
 comp("c-sand","sandbox",["runner","cloud","ctf"]),
 conn("b-gw","browser","gateway","HTTPS","PUBLIC_BASE_URL"),
 conn("gw-al","gateway","allocator","HTTP"),
 conn("gw-wt","gateway","web-terminal","HTTP","after allocator auth-check"),
 conn("gw-git","gateway","git-server","HTTP"),
 conn("gw-pr","gateway","presentation","HTTP"),
 conn("gw-mod","gateway","modules","HTTP","manifest routes"),
 conn("al-wt","allocator","web-terminal","HTTP","control API"),
 conn("wt-git","web-terminal","git-server","HTTP","git clone / push"),
 conn("mod-run","modules","runner"),conn("mod-cloud","modules","cloud")]
doc("topiary.architecture.json","Topiary: lab stack","Networks, trust boundaries and request flow of a running workshop",n,r)
