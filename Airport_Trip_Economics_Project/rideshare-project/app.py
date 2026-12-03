from pathlib import Path
import json,pandas as pd,streamlit as st
P=Path(__file__).parent/'data'; r=json.loads((P/'results.json').read_text()); s=pd.DataFrame(r['summary']).set_index('segment')
st.set_page_config(page_title='Airport Trip Economics',layout='wide'); st.title('Airport Trip Economics'); st.caption('METRO MOBILITY | BUS 310 | Decision dashboard')
st.markdown('**Decision:** Investigate distance-sensitive airport pricing; pilot before changing prices across the network.')
a,b,c=st.columns(3); a.metric('Completed trips',f"{r['baseline']['n']:,}"); b.metric('Airport average fare','$51.62','+$19.14 vs non-airport'); c.metric('Airport fare / km','$1.98','−15.34% vs non-airport')
tabs=st.tabs(['Revenue','Cancellations','Fare estimator','Cancellation estimator','Evidence & limitations'])
with tabs[0]:
    a,b=st.columns(2)
    with a: st.subheader('Average fare ($)'); st.bar_chart(s.fare); st.write('Airport rides earn $19.14 more per completed trip.')
    with b: st.subheader('Average fare per km ($)'); st.bar_chart(s.fare_per_km); st.write('Airport rides earn $0.36 less per kilometer.')
    st.subheader('Average distance (km)'); st.bar_chart(s.distance); st.write('Longer trips may explain part of the fare gap. Fare is not profit.')
with tabs[1]:
    st.subheader('Cancellation rate (%)'); st.bar_chart(s.cancellation_rate*100); st.write('No convincing evidence of a difference (p = 0.344). In-progress rides excluded.')
for tab,name in zip(tabs[2:4],['linear','logistic']):
    with tab:
        g=pd.read_csv(P/f'{name}_predictions.csv'); a,b,c=st.columns(3); p=a.selectbox('Pickup zone',sorted(g.pickup.unique()),key=name+'p'); d=b.selectbox('Destination zone',sorted(g.dropoff.unique()),key=name+'d'); h=c.slider('Request hour (recorded clock)',0,23,12,key=name+'h'); row=g[(g.pickup==p)&(g.dropoff==d)&(g.hour==h)].iloc[0]; v=row.prediction
        st.metric('Estimated fare for a completed ride' if name=='linear' else 'Estimated cancellation probability',f'${v:.2f}' if name=='linear' else f'{v:.1%}'); st.caption(f'{row.observed_train} matching training trips; destination assumed known at booking.')
        if row.observed_train<10: st.warning('Few or no matching training trips; estimate may be unreliable.')
        st.warning('Illustrative only: held-out RMSE $20.39; unequal residual variance.' if name=='linear' else 'Not suitable for operational decisions: held-out AUC 0.523, near random ranking.')
with tabs[4]:
    st.subheader('Verified baseline'); st.write(r['baseline']); st.dataframe(s); st.write('SQL and Python agree on group counts, mean fares, mean fare/km and cancellation rates. Welch tests for fare comparisons; Pearson chi-square for cancellation. Models use an 80/20 random holdout (seed 42).')
    st.write('Fare comparisons exclude 3,173 non-completed trips. Cancellation analysis excludes 207 unresolved trips. No rows lost in location joins. Observational data do not prove price changes cause demand changes; repeated riders/drivers and city differences may affect inference. Actual costs, price elasticity and booking-time destination availability are not established.'); st.json({k:r[k] for k in ['total_fare','fare_per_km','chi']},expanded=False)
    st.write('Pilot with transparent prices; measure net contribution, completion, demand and customer satisfaction against a comparison group. Do not deploy the cancellation model.')
