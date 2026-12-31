"""Writes the SYNTHETIC demo fixtures. Numbers are invented, not market data."""
import json, random, glob
NOTE = "SYNTHETIC DEMO DATA - not a real valuation or quote"
def save(name, data):
    json.dump({"_notice": NOTE, **data}, open(f"fixtures/{name}.json", "w"), indent=1)
r, market = random.Random(7), {}
for f in sorted(glob.glob("deals/*/deal.json")):
    d = json.load(open(f))
    sqft = int(500 + 220*d["beds"] + 180*d["baths"] + r.randint(-120, 220))
    base, spread = r.randint(145, 190), r.choice([.05, .07, .08, .18])
    comps = []
    for i in range(4):
        s = int(sqft*r.uniform(.9, 1.1)); p = round(base*(1+spread*(-1, -.3, .3, 1)[i]))
        comps.append({"name": f"Synthetic comp {d['id']}-{i+1}", "sqft": s, "price_per_sqft": p, "sale_price": s*p,
                      "condition": r.choice(["renovated", "updated"]), "sale_date": f"2026-{r.randint(5,11):02d}-{r.randint(1,28):02d}"})
    market[str(d["id"])] = {"sqft": sqft, "comps": comps}
save("market_comps", {"properties": market})
save("repair_estimates", {"contingency_pct": 15, "unseen_allowance": 10000, "costs": {
 "paint": 4000, "flooring": 7000, "kitchen": 15000, "kitchen_light": 5000, "bath": 8000, "bath_light": 2500,
 "electrical_check": 1500, "carpentry": 2500, "water_damage": 12000, "mold": 6000, "flood": 40000, "gut": 90000}})
save("assumptions", {"acquisition_pct": 2, "selling_pct": 7, "monthly_holding": 1800, "holding_months": 6,
                     "fixed_costs": 3000, "target_profit": 30000})
# id: category, photo number, what is visible
F = {
1:"paint,1,dated walls and trim;flooring,3,worn bare subfloor",
2:"paint,1,dated two-tone walls;flooring,2,stained floor covering",
3:"flood,1,drywall cut to flood line with exposed studs;kitchen,4,cabinets and floor damaged",
4:"kitchen_light,1,dated kitchen;paint,2,walls need repaint",
5:"kitchen_light,2,open wall section and dated backsplash;paint,1,touch-up",
6:"paint,2,dark accent walls",
7:"paint,2,strong wall colours;flooring,4,worn wood floor;mold,3,wall staining that may be mould;kitchen,1,worn counters and missing appliance",
8:"paint,1,light refresh",
9:"electrical_check,1,electrical panel open and needs a licensed check",
10:"gut,1,stripped to studs with debris",
11:"bath,2,damaged vanity and stained floor;kitchen,3,broken cabinets;paint,1,scuffed walls",
12:"paint,2,refresh;carpentry,1,interior courtyard glazing and wood trim need checking",
13:"flooring,1,soiled carpet with debris;carpentry,2,detached closet door",
14:"paint,1,refresh",
15:"kitchen,3,dirty dated kitchen;flooring,4,worn stair carpet;paint,1,repaint",
16:"water_damage,1,ceiling stain and open hole from a likely leak;mold,2,ceiling spotting that may be mould;flooring,2,damaged floor",
17:"paint,1,light refresh",
18:"flooring,1,stained carpet;bath_light,2,shower needs cleaning and regrout",
19:"flooring,1,badly stained carpet;bath,3,dated vanity and open ceiling holes;paint,2,repaint",
20:"kitchen_light,1,dated cabinets and wallpaper border;paint,2,light refresh"}
save("findings", {"reviewed": "AI review of static interior photos; not an inspection", "properties": {
 str(k): [dict(zip(("category","photo","note"), (c, int(p), n))) for c,p,n in (x.split(",",2) for x in v.split(";"))] for k,v in F.items()}})
