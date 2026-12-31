"""Deterministic underwriting. No AI, no network."""
import glob, json, math, re
from pathlib import Path
ROOT = Path(__file__).parent
ORDER = ["SHORTLIST", "NEGOTIATE", "INSPECT", "PASS"]
MAJOR = {"gut": "full gut", "flood": "flood damage", "water_damage": "leak/water damage", "mold": "possible mould"}
NEGOTIABLE = 0.80  # MAO at least 80% of asking is worth an offer
NEXT = {"SHORTLIST": "Book a walkthrough and pull real comps before offering.",
        "NEGOTIATE": "Offer no more than the MAO, subject to inspection.",
        "INSPECT": "Do not offer yet. Get more photos and an inspection.",
        "PASS": "Skip unless the seller drops the price sharply."}

def number(value):
    """'$1,85,000.50' -> 185000.5. Rejects text, negatives, nan and inf."""
    text = str(value).strip().replace(",", "").removeprefix("$")
    if not re.fullmatch(r"\d+(\.\d+)?|\.\d+", text) or not math.isfinite(float(text)):
        raise ValueError(f"Enter a positive number, not {value!r}")
    return float(text)

def profit(arv, price, repairs, a):
    return (arv - price - repairs - a["monthly_holding"]*a["holding_months"]
            - arv*a["selling_pct"]/100 - price*a["acquisition_pct"]/100 - a["fixed_costs"])

def mao(arv, repairs, a):
    left = (arv - repairs - a["monthly_holding"]*a["holding_months"] - arv*a["selling_pct"]/100
            - a["fixed_costs"] - a["target_profit"])
    return left / (1 + a["acquisition_pct"]/100)

def verdict(price, offer, best_offer, photos, major):
    if best_offer < price*NEGOTIABLE:
        return "PASS", "Too expensive even at the high resale estimate."
    if major:
        return "INSPECT", "Major damage seen: " + ", ".join(major) + "."
    if photos <= 2:
        return "INSPECT", f"Only {photos} photo(s), so repairs are mostly unknown."
    if price <= offer:
        return "SHORTLIST", "Asking price is at or below your maximum offer."
    if offer >= price*NEGOTIABLE:
        return "NEGOTIATE", f"Works if the price drops by ${price-offer:,.0f}."
    return "PASS", "Asking price is far above your maximum offer."

def load(name):
    return json.loads((ROOT/"fixtures"/f"{name}.json").read_text())

def deals():
    return sorted((dict(json.loads(Path(f).read_text()), folder=Path(f).parent.name)
                   for f in glob.glob(str(ROOT/"deals/*/deal.json"))), key=lambda d: d["id"])

def analyse(deal, overrides=None):
    o = {k: v for k, v in (overrides or {}).items() if str(v).strip()}
    key, rep = str(deal["id"]), load("repair_estimates")
    a = {k: number(o.get(k, v)) for k, v in load("assumptions").items() if not k.startswith("_")}
    market = load("market_comps")["properties"][key]
    prices = sorted(c["price_per_sqft"] for c in market["comps"])
    mid = (prices[(len(prices)-1)//2] + prices[len(prices)//2]) / 2
    arv = {"low": prices[0]*market["sqft"], "base": mid*market["sqft"], "high": prices[-1]*market["sqft"]}
    if "arv" in o:
        arv = dict.fromkeys(arv, number(o["arv"]))
    items = [dict(f, cost=rep["costs"][f["category"]]) for f in load("findings")["properties"].get(key, [])]
    visible = sum(i["cost"] for i in items)
    contingency = (visible + rep["unseen_allowance"]) * rep["contingency_pct"]/100
    repairs = visible + rep["unseen_allowance"] + contingency
    price, photos = deal["asking_price"], len(deal["photos"])
    major = [MAJOR[c] for c in dict.fromkeys(i["category"] for i in items) if c in MAJOR]
    offer = mao(arv["base"], repairs, a)
    label, reason = verdict(price, offer, mao(arv["high"], repairs, a), photos, major)
    risks = ["No exterior, roof, foundation or HVAC photos."]
    if photos <= 2: risks.append(f"Low photo count ({photos}).")
    if deal["year_built"] < 1978: risks.append(f"Built {deal['year_built']}: possible lead paint.")
    if major: risks.append("Major damage: " + ", ".join(major) + ".")
    wide = (arv["high"]-arv["low"])/arv["base"] > .25
    if wide: risks.append("Comparable sales vary widely, so resale value is shaky.")
    # Confidence: how much we know. It is never High without exterior photos.
    confidence = "Low" if photos <= 2 or major or wide else "Medium"
    costs = {"Purchase (asking)": price, "Visible repairs": visible, "Unseen items allowance": rep["unseen_allowance"],
             "Contingency": contingency, "Holding": a["monthly_holding"]*a["holding_months"],
             "Selling": arv["base"]*a["selling_pct"]/100, "Acquisition": price*a["acquisition_pct"]/100, "Fixed": a["fixed_costs"]}
    return dict(deal, verdict=label, reason=reason, next_action=NEXT[label], arv=arv, mao=offer,
                profit=profit(arv["base"], price, repairs, a), confidence=confidence, risks=risks,
                items=items, costs=costs, sqft=market["sqft"], comps=market["comps"], assumptions=a)

def ranked():
    return sorted(map(analyse, deals()), key=lambda r: (ORDER.index(r["verdict"]), -r["profit"]))
