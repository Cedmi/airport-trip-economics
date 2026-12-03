# Airport Trip Economics | BUS 310
Should Metro Mobility adopt separate airport pricing based on average fares and fare per kilometer compared with non-airport trips?

## Reproduce (Python 3.12 recommended)
1. Obtain the original course rideshare.db privately. Do not commit it.
2. `python -m venv .venv` then on Windows PowerShell `.venv\Scripts\Activate.ps1`.
3. `pip install -r requirements.txt`
4. `python analysis/run.py /path/to/rideshare.db` (read-only SQLite; regenerates aggregate results and prediction grid).
5. `streamlit run app.py` (works with bundled aggregate outputs without database).
6. Create a GitHub repository, upload this folder's contents, deploy app.py via https://share.streamlit.io using Python 3.12. Add the real public URL here: **pending deployment**. Test in a private browser window.

Course MCP connection is pending instructor command/args; analysis used the uploaded SQLite file directly, not MCP. AI-assisted route per setup guide. No actual KNIME workflow supplied; see KNIME_PLAN.md for optional independent implementation. The final upload format and group names are not confirmed.

## Methods and limitations
Airport means pickup zone_type airport, across all cities. Join both locations by primary key: 20,000 before/after, no drops. Completed fare sample 16,827 (3,173 excluded); final cancellation sample 19,793 (207 excluded). No invalid fare/distance or missing model predictors in eligible data. Fare/km is mean of individual ratios, not aggregate fare divided by aggregate distance. SQL verification independently aggregates pickup join; Python assertions match four metrics in both groups. Welch two-sided tests, Pearson chi-square, nominal alpha .05; even Bonferroni .0167 leaves conclusions unchanged. Random 80/20 holdout seed 42; categorical predictors, HC3 robust OLS standard errors. Residual variance is unequal (Breusch–Pagan p < .001); prediction uncertainty varies. Logistic converged, ample events, but poor discrimination. Random split does not establish future or new-driver generalization; repeated trips and city effects may compromise independence; no causal claim. Destination assumed known at request, not verified. No actual trip distance used for prediction. All figures are fare revenue, not profit. No raw trip-level data in repository.
