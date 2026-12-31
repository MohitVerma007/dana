# Dana's Deal Triage

## The task
Dana flips houses and lost money on 6 of her last 20. She has 20 new deals. Build one tool that helps her make fewer mistakes and spend less time.

## Architecture
![Architecture diagram](architecture.png)

## Run
`python3 app.py`, then open http://127.0.0.1:8000 (Python 3.9+, nothing to install).
Test: `python3 test_logic.py`

House photos are private and not in the repo. Put them in `deals/<house>/photos/`.

## My decisions

| Decision | Why |
|---|---|
| Rank all deals on one screen | Dana sees which house to check first |
| Show a max offer | It helps her avoid paying too much |
| Fixed formulas for money | Same input gives the same answer, and it can be checked |
| Review photos with AI before running | No AI call or API key needed while the app runs |
| Show warnings and confidence | Photos cannot show everything |

## Data

| Data | Source |
|---|---|
| Address, price, beds, baths, year, occupancy, photos | Given in the assignment |
| Home size and comparable sales | **Artificial** (random demo data) |
| Repair costs, other costs, target profit | **Assumed** |
| Visible repair notes | AI photo review, saved in advance (not an inspection) |

The given data was not enough to make an investment decision. For real use, replace the artificial data with real sales data and contractor quotes.

## How it works
Deal data + saved photo notes + demo data → `logic.py` → ranked list on screen

## Formulas

| Term | Meaning |
|---|---|
| ARV (resale value) | Home size × median comparable price per sq ft |
| Repairs | (Visible repairs + $10,000 for unseen items) + 15% |
| Holding | $1,800 × 6 months |
| Selling cost | 7% of ARV |
| Max offer | (ARV − repairs − holding − selling − $3,000 fixed − $30,000 profit) ÷ 1.02 |
| Profit at asking | ARV − asking − repairs − holding − selling − $3,000 − 2% of asking |

## Status (checked in this order)

| Status | Meaning |
|---|---|
| PASS | Skip: even at the highest resale value, max offer is under 80% of asking |
| INSPECT | Check first: major damage, or only 1–2 photos |
| SHORTLIST | Visit: asking price is at or below max offer |
| NEGOTIATE | Ask for a lower price: max offer is at least 80% of asking |
| PASS | Skip: everything else |

## Limits
- Results are a demo, not real investment advice.
- No roof, foundation, exterior or HVAC photos.
- A new deal also needs size and comparable sales, otherwise the list does not load.
- Changes made on screen are not saved.