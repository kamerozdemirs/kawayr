import argparse,json,csv
from .advanced import Circuit, read_catalog, rank, current_from_power, fault_energy
from .catalog import FAMILIES
from dataclasses import asdict

def main():
    p=argparse.ArgumentParser(description='Kawayr LV engineering screening; NOT installation approval')
    sub=p.add_subparsers(dest='command',required=True)
    sub.add_parser('families')
    s=sub.add_parser('screen')
    s.add_argument('catalog'); s.add_argument('--voltage',type=float,required=True); s.add_argument('--length',type=float,required=True)
    g=s.add_mutually_exclusive_group(required=True); g.add_argument('--current',type=float); g.add_argument('--power',type=float)
    s.add_argument('--system',choices=['dc','single','three'],default='single'); s.add_argument('--pf',type=float,default=1); s.add_argument('--efficiency',type=float,default=1); s.add_argument('--demand',type=float,default=1)
    s.add_argument('--temperature',type=float,default=70); s.add_argument('--limit',type=float,required=True); s.add_argument('--method',required=True)
    s.add_argument('--factor',type=float,action='append',default=[]); s.add_argument('--breaker',type=float); s.add_argument('--overload-i2',type=float); s.add_argument('--fault-i2t',type=float)
    s.add_argument('--upstream-drop',type=float,default=0); s.add_argument('--min-area',type=float,default=0); s.add_argument('--csv-output')
    a=p.parse_args()
    if a.command=='families':
        print(json.dumps([asdict(x) for x in FAMILIES],indent=2)); return 0
    try:
        i=a.current if a.current is not None else current_from_power(a.power,a.voltage,a.system,a.pf,a.efficiency,a.demand)
        rows=rank(read_catalog(a.catalog),Circuit(a.voltage,i,a.length,a.system,a.pf,a.temperature,a.limit,a.method,tuple(a.factor),a.breaker,a.fault_i2t,a.overload_i2,a.upstream_drop,a.min_area))
        if a.csv_output:
            flat=[{**{k:v for k,v in r.items() if k!='checks'},**r['checks']} for r in rows]
            with open(a.csv_output,'w',newline='',encoding='utf-8') as f:
                w=csv.DictWriter(f,fieldnames=list(flat[0])); w.writeheader(); w.writerows(flat)
        print(json.dumps({'warning':'Screening only; verify input data and all protection/local requirements independently.','results':rows},indent=2)); return 0 if any(r['status']=='passes_model_checks' for r in rows) else 1
    except (OSError,ValueError) as e: p.error(str(e))
if __name__=='__main__': raise SystemExit(main())
