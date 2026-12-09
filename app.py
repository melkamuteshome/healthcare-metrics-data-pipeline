from pathlib import Path
import pandas as pd
import streamlit as st
import plotly.express as px

st.set_page_config(page_title='Healthcare Staffing Analytics', layout='wide')
ROOT = Path(__file__).resolve().parent / 'dashboard_data'
@st.cache_data
def load(name):
    return pd.read_csv(ROOT / 'metrics' / f'{name}_metrics.csv', dtype={'provider_id': str})

def chart(df, x, y, title, horizontal=False):
    fig = px.bar(df, x=y if horizontal else x, y=x if horizontal else y,
                 orientation='h' if horizontal else 'v', title=title)
    st.plotly_chart(fig, width="stretch")

def table(df):
    st.dataframe(df, width="stretch", hide_index=True)
    st.download_button('Download displayed data', df.to_csv(index=False), 'healthcare_metrics.csv', 'text/csv')

st.title('Healthcare Staffing Analytics')
st.caption('Q2 2024 | Validated analytical CSV snapshot | Not a live Redshift connection')
page = st.sidebar.radio('Dashboard', ['Executive Overview','State Performance','Facility Performance','Staffing Trends','Workforce Composition','Capacity and Occupancy','Data Quality'])
try:
    n = load('national').iloc[0]
    if page == 'Executive Overview':
        for cols, metrics in [(st.columns(3), [('Reporting facilities',f'{n.facility_count:,.0f}'),('Nursing hours',f'{n.total_nursing_hours:,.0f}'),('Resident days',f'{n.resident_days:,.0f}')]),(st.columns(3), [('HPRD',f'{n.hprd:.4f}'),('Estimated occupancy',f'{n.estimated_occupancy_pct:.2f}%'),('Contract staffing',f'{n.contract_hours_pct:.2f}%')])]:
            for col,(label,value) in zip(cols,metrics): col.metric(label,value)
        w=load('weekend'); chart(w,'day_type','hprd','Weekday vs weekend HPRD')
        v=w.set_index('day_type').hprd
        if 'Weekday' in v and 'Weekend' in v and v['Weekday']>0:
            st.metric('Weekend staffing reduction',f"{100*(v['Weekday']-v['Weekend'])/v['Weekday']:.2f}%")
    elif page == 'State Performance':
        d=load('state'); metric=st.selectbox('Metric',['hprd','estimated_occupancy_pct','contract_hours_pct','facility_count']); chart(d.sort_values(metric),'state',metric,'State comparison',True); table(d)
    elif page == 'Facility Performance':
        d=load('facility'); state=st.selectbox('State',['All']+sorted(d.state.dropna().unique().tolist())); q=st.text_input('Facility name or provider ID');
        if state!='All': d=d[d.state==state]
        if q: d=d[d.facility_name.fillna('').str.contains(q,case=False,regex=False)|d.provider_id.fillna('').str.contains(q,regex=False)]
        metric=st.selectbox('Sort by',['hprd','estimated_occupancy_pct','contract_hours_pct']); table(d.sort_values(metric,ascending=False))
    elif page == 'Staffing Trends':
        d=load('monthly').sort_values(['year','month']); st.plotly_chart(px.line(d,x='month_name',y='hprd',markers=True,title='Monthly HPRD'),width="stretch"); chart(load('weekend'),'day_type','hprd','Weekday vs weekend staffing'); table(d)
    elif page == 'Workforce Composition':
        d=pd.DataFrame({'Type':['Employee','Contract'],'Hours':[n.total_employee_hours,n.total_contract_hours]}); st.plotly_chart(px.pie(d,names='Type',values='Hours',title='Nursing hours by employment type'),width="stretch")
        for name,key in [('ownership','ownership_type'),('provider_type','provider_type')]: chart(load(name),key,'contract_hours_pct','Contract staffing percentage by '+key,True)
    elif page == 'Capacity and Occupancy':
        st.metric('Estimated occupancy',f'{n.estimated_occupancy_pct:.2f}%'); st.metric('Capacity coverage',f'{n.capacity_coverage_pct:.2f}%'); st.metric('Capacity exceeded facility-days',f'{n.capacity_exceeded_days:,.0f}'); chart(load('state').sort_values('estimated_occupancy_pct'),'state','estimated_occupancy_pct','Estimated occupancy by state (%)',True); st.info('Occupancy uses eligible resident-days divided by eligible bed-days. Values above 100% are retained for investigation.')
    else:
        keys=['zero_census_records','zero_staffing_records','high_hprd_records','unmatched_provider_records','capacity_exceeded_days']; table(pd.DataFrame({'Indicator':keys,'Records':[n[k] for k in keys]})); st.caption('These indicators may overlap and do not necessarily indicate pipeline failures.')
        for filename in ['warehouse_validation.json','gold_final_validation.csv','redshift_kpi_reconciliation.csv','kpi_validation.csv']:
            paths=list(ROOT.rglob(filename))
            if paths:
                d=pd.read_json(paths[0]) if filename.endswith('.json') else pd.read_csv(paths[0]); st.subheader(filename); st.write(f"Passed: {d.status.eq('PASS').sum()} / {len(d)}"); st.dataframe(d,hide_index=True,width="stretch")
            else: st.warning(f'Missing report: {filename}')
except (FileNotFoundError, KeyError, IndexError, ValueError) as exc:
    st.error(f'Unable to load expected project data: {exc}')


