import json
def N(i,t,n,d,**m):
    x={"unique-id":i,"node-type":t,"name":n,"description":d}
    if m: x["metadata"]=[m]
    return x
def C(i,s,d,proto,desc=None,**m):
    r={"unique-id":i,"protocol":proto,"relationship-type":{"connects":{"source":{"node":s},"destination":{"node":d}}}}
    if desc:r["description"]=desc
    if m:r["metadata"]=[m]
    return r
def IN(i,c,ns,desc=None): return {"unique-id":i,"relationship-type":{"composed-of":{"container":c,"nodes":ns}}}
nodes=[
 N("enduser","actor","End user","Customer browser"),
 N("internet-a","network","Internet (client side)","Public internet between user and Cloudflare"),
 N("cloudflare","net:cdn","Cloudflare","CDN, DNS, DDoS protection, edge proxy",owner="netsec"),
 N("internet-b","network","Internet (origin side)","Public internet between Cloudflare and our WAF"),
 N("waf","net:waf","WAF","Web application firewall; only accepts Cloudflare source ranges",zone="edge"),
 N("azure","system","Azure","Azure landing zone"),
 N("az-gw","net:gateway","Azure gateway","Front door / application gateway",zone="azure"),
 N("az-app","service","Azure app tier","Web and API workloads",zone="azure"),
 N("az-er","net:gateway","ExpressRoute gateway","Private link to the data centre",zone="azure"),
 N("carrier-a","network","Carrier A","First carrier network"),
 N("carrier-b","network","Carrier B","Second carrier network"),
 N("er-circuit","network","ExpressRoute circuit","Private circuit between Azure and the data centre"),
 N("datacenter","system","Data centre","Primary on-prem site"),
 N("dc-edge-fw-1","net:firewall","Edge firewall 1","Internet-facing firewall, active",zone="dmz",ha="active"),
 N("dc-edge-fw-2","net:firewall","Edge firewall 2","Internet-facing firewall, standby",zone="dmz",ha="standby"),
 N("f5-1","net:load-balancer","F5 BIG-IP 1","Load balancer and TLS termination, active",zone="dmz",ha="active"),
 N("f5-2","net:load-balancer","F5 BIG-IP 2","Load balancer, standby",zone="dmz",ha="standby"),
 N("core-fw","net:firewall","Internal firewall","Segments DMZ from backend",zone="core"),
 N("backend-app","service","Backend app servers","Internal application tier",zone="backend"),
 N("backend-db","database","Backend database","Internal data tier",zone="backend"),
]
rels=[
 IN("c-azure","azure",["az-gw","az-app","az-er"]),
 IN("c-dc","datacenter",["dc-edge-fw-1","dc-edge-fw-2","f5-1","f5-2","core-fw","backend-app","backend-db"]),
 # path A: end user -> internet -> cloudflare -> internet -> WAF -> Azure -> (ExpressRoute) -> DC -> backend
 C("a1","enduser","internet-a","HTTPS"),C("a2","internet-a","cloudflare","HTTPS","TLS to Cloudflare edge"),
 C("a3","cloudflare","internet-b","HTTPS","re-encrypted to origin"),C("a4","internet-b","waf","HTTPS"),
 C("a5","waf","az-gw","HTTPS"),C("a6","az-gw","az-app","HTTPS"),
 C("a7","az-app","az-er","TCP"),C("a8","az-er","er-circuit","TCP","private peering"),
 C("a9","er-circuit","dc-edge-fw-1","TCP"),C("a10","dc-edge-fw-1","f5-1","HTTPS"),
 C("a11","f5-1","core-fw","HTTPS"),C("a12","core-fw","backend-app","HTTPS"),C("a13","backend-app","backend-db","JDBC"),
 # path B: internet -> two carriers -> DC edge
 C("b1","internet-a","carrier-a","TCP","BGP transit, primary"),C("b2","internet-a","carrier-b","TCP","BGP transit, secondary"),
 C("b3","carrier-a","dc-edge-fw-1","TCP"),C("b4","carrier-b","dc-edge-fw-2","TCP"),
 C("b5","dc-edge-fw-2","f5-2","HTTPS"),C("b6","f5-2","core-fw","HTTPS"),
 # HA
 C("ha-fw","dc-edge-fw-1","dc-edge-fw-2","TCP","HA sync"),C("ha-f5","f5-1","f5-2","TCP","config and connection sync"),
]
def T(r,n,d): return {"relationship-unique-id":r,"sequence-number":n,"description":d}
flows=[
 {"unique-id":"user-to-app","name":"End user to backend via Cloudflare, WAF and Azure","description":"Customer web traffic","transitions":[
   T("a1",1,"User sends request"),T("a2",2,"Cloudflare terminates TLS, applies DDoS and bot rules"),T("a3",3,"Cloudflare forwards to origin"),
   T("a4",4,"Only Cloudflare ranges reach the WAF"),T("a5",5,"WAF inspects and forwards to Azure"),T("a6",6,"Gateway routes to app tier"),
   T("a7",7,"App tier calls on-prem services"),T("a8",8,"Over ExpressRoute"),T("a9",9,"Edge firewall filters"),T("a10",10,"F5 load balances"),
   T("a11",11,"Internal firewall segments"),T("a12",12,"Backend app server handles request"),T("a13",13,"Reads database")]},
 {"unique-id":"carrier-ingress","name":"Internet to data centre via two carriers","description":"Direct partner and management traffic over carrier links","transitions":[
   T("b1",1,"Primary carrier path"),T("b3",2,"Carrier A hands off to edge firewall 1"),T("a10",3,"Firewall forwards to F5"),T("a11",4,"Internal firewall"),T("a12",5,"Backend")]},
]
d={"$schema":"https://calm.finos.org/release/1.2/meta/calm.json","$id":"https://example.invalid/network.architecture.json","title":"End-to-end network: user to backend",
   "description":"Cloudflare, WAF, Azure, ExpressRoute, two carriers, data-centre firewalls and F5s","nodes":nodes,"relationships":rels,"flows":flows}
json.dump(d,open("network.architecture.json","w"),indent=2)
print(len(nodes),"nodes",len(rels),"relationships")
