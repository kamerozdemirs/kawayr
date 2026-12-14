"""Family index, NOT a manufacturer electrical ratings database."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Family:
    code: str
    group: str
    material: str
    insulation: str
    scope: str = 'lv-power'
    aliases: tuple = ()

FAMILIES = (
    Family('H07V-U','building','copper','PVC',aliases=('NYA',)),
    Family('H07V-R','building','copper','PVC'),
    Family('H07V-K','building','copper','PVC',aliases=('NYAF',)),
    Family('H05V-K','building','copper','PVC'),
    Family('NYM','building','copper','PVC',aliases=('NVV',)),
    Family('NYIFY','building','copper','PVC'),
    Family('NYY','power','copper','PVC',aliases=('YVV',)),
    Family('NAYY','power','aluminium','PVC'),
    Family('N2XY','power','copper','XLPE',aliases=('YXV',)),
    Family('NA2XY','power','aluminium','XLPE',aliases=('YAXV',)),
    Family('H05VV-F','flexible','copper','PVC',aliases=('TTR',)),
    Family('H07RN-F','flexible','copper','rubber'),
    Family('H05RR-F','flexible','copper','rubber'),
    Family('H07V2-K','building','copper','heat-resistant PVC'),
    Family('N2XH','halogen-free','copper','XLPE'),
    Family('NA2XH','halogen-free','aluminium','XLPE'),
    Family('NHXMH','halogen-free','copper','halogen-free compound'),
    Family('H07Z1-K','halogen-free','copper','halogen-free compound'),
    Family('NYRY','armoured','copper','PVC'),
    Family('NYBY','armoured','copper','PVC'),
    Family('N2XRY','armoured','copper','XLPE'),
    Family('NYCY','concentric','copper','PVC'),
    Family('H1Z2Z2-K','solar','copper','crosslinked compound','solar'),
    Family('PV1-F','solar','copper','crosslinked compound','solar'),
    Family('H07BZ5-F','EV','copper','compound','special'),
    Family('N2XSY','medium-voltage','copper','XLPE','mv'),
    Family('NA2XSY','medium-voltage','aluminium','XLPE','mv'),
    Family('N2XS2Y','medium-voltage','copper','XLPE','mv'),
    Family('NA2XS2Y','medium-voltage','aluminium','XLPE','mv'),
    Family('LIYCY','control','copper','PVC','signal'),
    Family('LIYY','control','copper','PVC','signal'),
    Family('CAT5e','data','varies','varies','signal'),
    Family('CAT6','data','varies','varies','signal'),
    Family('CAT6A','data','varies','varies','signal'),
    Family('RG-6','coaxial','varies','varies','signal'),
    Family('RG-58','coaxial','varies','varies','signal'),
    Family('OS2','fiber','none','varies','optical'),
    Family('OM3','fiber','none','varies','optical'),
    Family('OM4','fiber','none','varies','optical'),
)

def get_family(code):
    key = code.strip().casefold()
    for f in FAMILIES:
        if key in (f.code.casefold(), *(a.casefold() for a in f.aliases)):
            return f
    raise ValueError(f'Unknown family: {code}; custom LV products may be entered in a CSV.')
