"""Auditable screening of user-supplied cable product data. No compliance certification."""
from dataclasses import dataclass, asdict
from math import sqrt, prod
import csv
from . import number, factors, MATERIALS
from .catalog import get_family

@dataclass(frozen=True)
class Cable:
    product: str
    family: str
    material: str
    area_mm2: float
    method: str
    loaded_cores: int
    ampacity_a: float
    resistance_20_ohm_km: float
    reactance_ohm_km: float
    max_temp_c: float
    k: float
    max_system_voltage_v: float
    source: str

    def __post_init__(self):
        if not all(isinstance(s,str) and s.strip() for s in (self.product,self.family,self.method,self.source)):
            raise ValueError('product, family, method and source required')
        if self.material not in MATERIALS:
            raise ValueError('only copper and aluminium are supported')
        if self.family.casefold() != 'custom-lv':
            f = get_family(self.family)
            if f.scope != 'lv-power' or f.material != self.material:
                raise ValueError('family outside LV power model or material mismatch')
        if self.loaded_cores not in (2,3):
            raise ValueError('loaded_cores must be 2 or 3')
        for field in ('area_mm2','ampacity_a','resistance_20_ohm_km','k','max_system_voltage_v'):
            number(field,getattr(self,field),strict=True)
        number('reactance_ohm_km',self.reactance_ohm_km)
        if not 20 <= number('max_temp_c', self.max_temp_c) <= 120:
            raise ValueError('max_temp_c outside model range')

@dataclass(frozen=True)
class Circuit:
    voltage_v: float
    current_a: float
    length_m: float
    system: str = 'single'
    power_factor: float = 1.0
    temperature_c: float = 70.0
    max_drop_percent: float = 3.0
    method: str = ''
    correction_factors: tuple = ()
    breaker_a: float = None
    fault_i2t_a2s: float = None
    overload_i2_a: float = None
    upstream_drop_percent: float = 0.0
    min_area_mm2: float = 0.0

    def __post_init__(self):
        factors(self.system,self.power_factor)
        number('voltage_v',self.voltage_v,strict=True)
        for f in ('current_a','length_m','upstream_drop_percent','min_area_mm2'):
            number(f,getattr(self,f))
        if not -20 <= number('temperature_c',self.temperature_c,-20) <= 120:
            raise ValueError('temperature outside model range')
        if not 0 < number('max_drop_percent',self.max_drop_percent) < 100:
            raise ValueError('drop limit must be between 0 and 100')
        if self.upstream_drop_percent >= 100:
            raise ValueError('upstream drop must be below 100%')
        for f in self.correction_factors:
            if not 0 < number('correction factor',f) <= 1:
                raise ValueError('only conservative factors in (0,1] supported')
        for f in ('breaker_a','fault_i2t_a2s','overload_i2_a'):
            if getattr(self,f) is not None: number(f,getattr(self,f),strict=True)


def current_from_power(power_w, voltage_v, system='single', power_factor=1., efficiency=1., demand=1.):
    """Power is useful output if efficiency < 1; demand is a user-defined factor."""
    from . import load_current
    for n,v in [('efficiency',efficiency),('demand',demand)]:
        if not 0 < number(n,v) <= 1: raise ValueError(n+' must be in (0,1]')
    return load_current(number('power_w',power_w)*demand/efficiency,voltage_v,system,power_factor)


def fault_energy(current_a, seconds):
    """Constant RMS fault approximation, use device let-through data when applicable."""
    t=number('seconds',seconds,strict=True)
    if t>5: raise ValueError('adiabatic approximation restricted to <=5 seconds')
    return number('fault current',current_a,strict=True)**2*t


def screen(cable, circuit):
    c,p=cable,circuit
    _,cores,pf=factors(p.system,p.power_factor)
    r=c.resistance_20_ohm_km*(1+MATERIALS[c.material][1]*(p.temperature_c-20))/1000
    x=0 if p.system=='dc' else c.reactance_ohm_km/1000
    i,l=p.current_a,p.length_m
    drop=(sqrt(3) if p.system=='three' else 2)*i*l*(r*pf+x*sqrt(max(0,1-pf*pf)))
    drop_pct=100*drop/p.voltage_v
    # Missing method or factors is explicitly unknown, never a pass.
    compatible = p.method.strip().casefold()==c.method.strip().casefold() and cores==c.loaded_cores
    iz=c.ampacity_a*prod(p.correction_factors) if compatible and p.correction_factors else None
    def check(v): return 'unknown' if v is None else ('pass' if v else 'fail')
    checks={
      'installation_data':check(compatible if p.method.strip() else None),
      'voltage_rating':check(p.voltage_v<=c.max_system_voltage_v),
      'temperature':check(p.temperature_c<=c.max_temp_c),
      'minimum_area':check(c.area_mm2>=p.min_area_mm2 if p.min_area_mm2 else None),
      'voltage_drop':check(drop_pct+p.upstream_drop_percent<=p.max_drop_percent),
      'ampacity':check(i<=iz if iz is not None else None),
      'breaker_current':check(i<=p.breaker_a<=iz if iz is not None and p.breaker_a is not None else None),
      'overload_i2':check(p.overload_i2_a<=1.45*iz if iz is not None and p.overload_i2_a is not None else None),
      'adiabatic_fault':check(p.fault_i2t_a2s<=(c.k*c.area_mm2)**2 if p.fault_i2t_a2s is not None else None),
    }
    state='fails' if 'fail' in checks.values() else ('incomplete' if 'unknown' in checks.values() else 'passes_model_checks')
    return {'product':c.product,'family':c.family,'area_mm2':c.area_mm2,'source':c.source,'current_a':i,'drop_v':drop,'drop_percent':drop_pct,'total_drop_percent':drop_pct+p.upstream_drop_percent,'corrected_ampacity_a':iz,'loss_w':cores*i*i*r*l,'checks':checks,'status':state}


def rank(cables,circuit):
    """Smallest section first within status; no candidate is certified safe."""
    order={'passes_model_checks':0,'incomplete':1,'fails':2}
    return sorted((screen(c,circuit) for c in cables),key=lambda r:(order[r['status']],r['area_mm2'],r['loss_w'],r['product']))


def read_catalog(path):
    with open(path,encoding='utf-8-sig',newline='') as f:
        rows=[]
        for line,row in enumerate(csv.DictReader(f),2):
            try:
                for key in ('area_mm2','ampacity_a','resistance_20_ohm_km','reactance_ohm_km','max_temp_c','k','max_system_voltage_v'):
                    row[key]=float(row[key])
                row['loaded_cores']=int(row['loaded_cores'])
                rows.append(Cable(**row))
            except (KeyError,TypeError,ValueError) as e:
                raise ValueError(f'CSV line {line}: {e}') from e
    if not rows: raise ValueError('empty catalog')
    return rows
