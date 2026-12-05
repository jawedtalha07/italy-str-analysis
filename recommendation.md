# Recommendation: Sicily or Bologna?

**Question:** A property-management company wants to grow in Italy. Should it expand
in Sicily or Bologna, which areas should it target, and how should it price?

## Answer in one line
**Expand in Bologna, starting in the historic centre (Porto–Saragozza and Santo Stefano).**
A typical listing there earns about 3× a Sicilian one, and demand holds up all year.

## Evidence
| | Bologna | Sicily |
|---|---:|---:|
| Active short-term listings | 3,556 | 28,434 |
| Median nightly price | €179 | €115 |
| Avg estimated occupancy | 28% | 16% |
| Median estimated revenue / listing / year | €13.8k | €4.2k |
| Quietest month vs average (reviews) | 0.57× (Jan) | 0.28× (Dec) |
| Listings run by hosts with 10+ properties | 32% | 15% |

Sources: `sql/results/01`, `05`, `07`, `09`, `11`.

## Recommendations
1. **Target Porto–Saragozza and Santo Stefano:** about €16.5k and €15.6k median revenue per
   listing per year, with 71% and 70% of listings run by multi-property hosts. The model is
   proven there. Navile (€12.2k) is a cheaper third option.
2. **Start 2–4 guest apartments at about €190–260/night**, the 4th price quintile of comparable
   listings in the centre (Porto–Saragozza €188–242, Santo Stefano €205–257). Only the top fifth
   earns more, and that band starts at €243–257 and runs up to €741. In Porto–Saragozza the €188–242 band
   shows 30% estimated occupancy and €23k revenue vs 35% and €14k for the cheapest fifth (≤€130).
   Treat this as a market benchmark, not proof that raising prices raises revenue (see
   Limitations), and test prices on our own listings. Keep the weekend premium modest: weekends
   are only ~2 points busier than weekdays.
3. **Invest in guest experience:** listings rated 4.85–4.95 show €25k estimated revenue vs €10k
   below 4.5 in Bologna. That gap is overstated by the method (both revenue and the top ratings go
   with more reviews), but the direction is consistent in both markets. A workspace and self
   check-in are the amenities that go with the biggest revenue gaps (+37%, +30%), which suits
   Bologna's business and university visitors.
4. **Avoid / deprioritise:** Bologna's outer quartieri (Savena €5.9k, Borgo Panigale €8.0k);
   in Sicily, the inland provinces (Enna, Caltanissetta) and a winter-heavy cost base. If Sicily
   is ever added, make it a seasonal second market in Taormina (€11.2k), Cefalù or Palermo city.

## Risks
- **Competition:** Bologna's top 10 hosts hold 15% of listings, so we enter against established managers.
- **Supply is small:** 3.6k active listings, so growth relies on winning owners from rivals, not just new stock.
- Regulation of short-term rentals in Italian cities is changing. Check the current local rules before committing.

## Limitations
- Occupancy is estimated from reviews (0.5 review rate, ≥3-night stays, 70% cap), not observed bookings.
  It matches Inside Airbnb's own estimate, so it shares that model's assumptions.
- Results describe **active** listings only (≥1 review in the last 12 months): 46% of Sicily's and
  24% of Bologna's listings were dropped as dormant.
- Prices are asking prices at the September snapshot, applied to every booked night of the year,
  so revenue is overstated where off-season prices are lower (most of all in Sicily). They were
  capped at each city's 99th percentile.
- Because revenue is price × review-based nights, and those nights barely change with price
  (correlation ≈ −0.1), higher price bands earn more almost by construction.
- Rating bands are linked to revenue partly through review counts: in Bologna the 4.85–4.95 band has
  a median of 20 reviews in the last 12 months, vs 7 in the 4.95–5 band and 5 below 4.5.
- The calendar has no prices and its "unavailable" days mix bookings with owner blocks.
- Sicily is a region and Bologna a city, so Sicily is compared at province and municipality level.
- Amenity and rating effects are correlations, not causes. Amenity groups under 30 listings are not reported.
- One snapshot per city (Sicily 25 Sep 2026, Bologna 19 Sep 2026).
