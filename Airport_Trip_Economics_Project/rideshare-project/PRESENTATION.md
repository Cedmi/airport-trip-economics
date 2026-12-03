# Panel / speaking notes
**Headline:** Higher airport fares do not mean higher revenue per kilometer.
- 20,000 trips; 16,827 completed. Airport 3,032 completed; non-airport 13,795.
- $51.62 vs $32.48 per completed ride; $19.14 difference (95% CI $18.14–$20.13).
- $1.98 vs $2.33 per km; airport earns $0.36 less per km (95% CI −$0.40 to −$0.32). Average distances 26.75 vs 16.10 km.
- Cancellation 14.47% vs 15.10%; no convincing difference.
- Fare estimator improves over average-only baseline but still misses by RMSE $20.39; cancellation estimator is near random.
**Recommendation:** Pilot transparent distance-sensitive pricing; do not impose a blanket surcharge or deploy cancellation scores. Compare net contribution, bookings, cancellations and satisfaction against a control; stop if customer or financial outcomes worsen. Costs and elasticity not available. Honest reporting, fair treatment and stewardship are guiding principles.
**Team roles (proposed):** one member explains revenue and data verification; another explains models, limitations and recommendation; both review code and dashboard.
**Judge questions:** Why Welch? Group variances/sample sizes differ. Why no causality? Observational comparison. Why exclude in-progress? Unknown final outcome. Why no actual distance in model? Not known at booking. Why keep weak model? Honest evidence against operational use. Where did numbers come from? queries/ and analysis/run.py; independent SQL aggregates match Python.
