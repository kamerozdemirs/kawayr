"""Optional Streamlit UI: streamlit run app.py. Not for installation approval."""
import csv, io, json, tempfile
from pathlib import Path
import streamlit as st
from kawayr.advanced import Circuit,read_catalog,rank,current_from_power
from kawayr.catalog import FAMILIES
from dataclasses import asdict
st.set_page_config(page_title='Kawayr',page_icon='⚡')
st.title('Kawayr · Cable screening')
st.warning('Educational screening only. No installation approval. Verify product data, protection and local rules independently.')
with st.expander('Cable family index'):
    st.dataframe([asdict(f) for f in FAMILIES],use_container_width=True)
st.download_button('Download blank CSV template',Path('examples/catalog_template.csv').read_bytes(),'catalog_template.csv','text/csv')
upload=st.file_uploader('Upload verified product catalog CSV',type=['csv'])
demo=st.checkbox('Use synthetic demo (NOT manufacturer data)')
system=st.selectbox('System',['single','three','dc'])
a,b=st.columns(2)
v=a.number_input('Voltage V (line-to-line for three-phase)',min_value=1.,value=400. if system=='three' else 230.,key='v-'+system)
l=b.number_input('One-way length m',min_value=0.,value=30.)
mode=st.radio('Load input',['Current A','Power W'],horizontal=True)
pf=1. if system=='dc' else a.number_input('Lagging power factor',min_value=.01,max_value=1.,value=1.)
if mode=='Current A': i=b.number_input('Current A',min_value=0.,value=20.)
else:
    w=b.number_input('Power W',min_value=0.,value=4600.)
    eff=a.number_input('Efficiency',min_value=.01,max_value=1.,value=1.)
    demand=b.number_input('Demand factor',min_value=.01,max_value=1.,value=1.)
    i=current_from_power(w,v,system,pf,eff,demand)
t=a.number_input('Conductor temperature °C',min_value=-20.,max_value=120.,value=70.)
limit=b.number_input('Total drop limit %',min_value=.01,max_value=99.,value=3.)
method=st.text_input('Exact installation method matching CSV',value='demo' if demo else '')
factors=st.text_input('Verified correction factors (comma separated; 1 if verified none)')
up=a.number_input('Upstream drop %',min_value=0.,max_value=99.,value=0.)
area=b.number_input('Required minimum area mm² (0 = not assessed externally)',min_value=0.,value=0.)
ib=st.text_input('Breaker rating A (optional)')
i2=st.text_input('Conventional operating current I2 A (optional)')
i2t=st.text_input('Verified fault let-through I²t A²s (optional)')
if st.button('Compare cable candidates'):
    try:
        if not upload and not demo: raise ValueError('Upload verified data or select demo.')
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'catalog.csv'; path.write_bytes(upload.getvalue() if upload else Path('examples/synthetic_catalog.csv').read_bytes())
            cs=read_catalog(path)
        if demo and not upload: st.error('SYNTHETIC DEMO: results are not usable for installations.')
        def opt(s): return float(s) if s.strip() else None
        p=Circuit(v,i,l,system,pf,t,limit,method,tuple(float(x) for x in factors.split(',') if x.strip()),opt(ib),opt(i2t),opt(i2),up,area)
        rows=rank(cs,p)
        flat=[{**{k:v for k,v in r.items() if k!='checks'},**r['checks']} for r in rows]
        st.dataframe(flat,use_container_width=True)
        buf=io.StringIO(); writer=csv.DictWriter(buf,fieldnames=list(flat[0]));writer.writeheader();writer.writerows(flat)
        st.download_button('Download screening CSV',buf.getvalue(),'screening.csv','text/csv')
        st.caption('passes_model_checks is not a safety or compliance decision. Unknown means data missing.')
    except (ValueError,OSError) as e: st.error(str(e))
