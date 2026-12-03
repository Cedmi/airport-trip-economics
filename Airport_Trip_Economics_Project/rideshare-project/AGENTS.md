# Project
BUS 310 airport pricing: compare all airport pickup trips to non-airport trips.
# Rules
Read-only database. Save relied-on SQL in queries/ and statistical code in analysis/. Report row counts after joins and filters. Reproduce 16,827 completed trips, mean $35.93, sample SD $26.44. Keep secrets and raw database private. Use booking-time predictors only; verify destination availability. Explain results in ordinary business language and distinguish association from causation. Maintain README and requirements.
# Commands
pip install -r requirements.txt
python analysis/run.py /path/to/rideshare.db
streamlit run app.py
