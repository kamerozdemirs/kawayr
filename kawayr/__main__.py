import argparse
from dataclasses import asdict
import json
from . import load_current, select_by_voltage_drop

def main():
    p = argparse.ArgumentParser(description='Kawayr: educational voltage-drop-only candidate sizing. NOT installation approval.')
    p.add_argument('--voltage', type=float, required=True, help='V; line-to-line for balanced three-phase')
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument('--power', type=float, help='electrical active input power in W')
    g.add_argument('--current', type=float, help='load current in A')
    p.add_argument('--length', type=float, required=True, help='one-way length in m')
    p.add_argument('--system', choices=['dc','single','three'], default='single')
    p.add_argument('--material', choices=['copper','aluminium'], default='copper')
    p.add_argument('--pf', type=float, default=1.0, help='lagging power factor')
    p.add_argument('--temperature', type=float, default=70, help='assumed conductor temperature C')
    p.add_argument('--reactance', type=float, default=0, help='ohm/km, zero means neglected')
    p.add_argument('--limit', type=float, required=True, help='user-defined maximum drop in percent')
    a = p.parse_args()
    try:
        i = a.current if a.current is not None else load_current(a.power,a.voltage,a.system,a.pf)
        result = select_by_voltage_drop(i,a.voltage,a.length,system=a.system,material=a.material,power_factor=a.pf,temperature_c=a.temperature,reactance_ohm_per_km=a.reactance,max_drop_percent=a.limit)
    except ValueError as e:
        p.error(str(e))
    print(json.dumps({'voltage_drop_only_candidate': asdict(result) if result else None, 'warning':'Not a safe cable recommendation. Verify ampacity, protective devices, fault withstand and local rules separately.'}, indent=2))
    return 0 if result else 1

if __name__ == '__main__':
    raise SystemExit(main())
