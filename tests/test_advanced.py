import unittest
from dataclasses import replace
from pathlib import Path
from math import sqrt
from kawayr.catalog import FAMILIES,get_family
from kawayr.advanced import Cable,Circuit,screen,rank,read_catalog,current_from_power,fault_energy

class AdvancedTests(unittest.TestCase):
    def setUp(self):
        self.c=Cable('demo','NYY','copper',4,'B2',2,32,4.7,.08,70,115,230,'synthetic')
        self.p=Circuit(230,20,30,method='B2',correction_factors=(.9,),breaker_a=25,overload_i2_a=36,fault_i2t_a2s=100000,min_area_mm2=1.5)
    def test_alias(self): self.assertEqual(get_family('nya').code,'H07V-U')
    def test_unique(self): self.assertEqual(len({f.code for f in FAMILIES}),len(FAMILIES))
    def test_unknown(self):
        with self.assertRaises(ValueError): get_family('bad')
    def test_mv_excluded(self):
        with self.assertRaises(ValueError): replace(self.c,family='N2XSY')
    def test_material(self):
        with self.assertRaises(ValueError): replace(self.c,material='aluminium')
    def test_custom(self): self.assertEqual(replace(self.c,family='custom-lv').family,'custom-lv')
    def test_pass(self): self.assertEqual(screen(self.c,self.p)['status'],'passes_model_checks')
    def test_iz(self): self.assertAlmostEqual(screen(self.c,self.p)['corrected_ampacity_a'],28.8)
    def test_derating(self): self.assertEqual(screen(self.c,replace(self.p,correction_factors=(.5,)))['checks']['ampacity'],'fail')
    def test_missing_factors(self): self.assertEqual(screen(self.c,replace(self.p,correction_factors=()))['status'],'incomplete')
    def test_missing_breaker(self): self.assertEqual(screen(self.c,replace(self.p,breaker_a=None))['status'],'incomplete')
    def test_wrong_method(self): self.assertEqual(screen(self.c,replace(self.p,method='C'))['status'],'fails')
    def test_wrong_cores(self): self.assertEqual(screen(self.c,replace(self.p,system='three'))['checks']['installation_data'],'fail')
    def test_fault(self): self.assertEqual(screen(self.c,replace(self.p,fault_i2t_a2s=300000))['checks']['adiabatic_fault'],'fail')
    def test_breaker(self): self.assertEqual(screen(self.c,replace(self.p,breaker_a=35))['checks']['breaker_current'],'fail')
    def test_overload(self): self.assertEqual(screen(self.c,replace(self.p,overload_i2_a=50))['checks']['overload_i2'],'fail')
    def test_upstream(self): self.assertEqual(screen(self.c,replace(self.p,upstream_drop_percent=2))['checks']['voltage_drop'],'fail')
    def test_minimum(self): self.assertEqual(screen(self.c,replace(self.p,min_area_mm2=6))['checks']['minimum_area'],'fail')
    def test_temp(self): self.assertEqual(screen(self.c,replace(self.p,temperature_c=90))['checks']['temperature'],'fail')
    def test_rating(self): self.assertEqual(screen(self.c,replace(self.p,voltage_v=400))['checks']['voltage_rating'],'fail')
    def test_drop_formula(self):
        r=screen(self.c,replace(self.p,temperature_c=20,power_factor=.8))
        self.assertAlmostEqual(r['drop_v'],2*20*30*(.0047*.8+.00008*.6))
        self.assertAlmostEqual(r['loss_w'],2*20**2*30*.0047)
    def test_three_formula(self):
        r=screen(replace(self.c,loaded_cores=3,max_system_voltage_v=400),replace(self.p,system='three',voltage_v=400,temperature_c=20,power_factor=.8))
        self.assertAlmostEqual(r['drop_v'],sqrt(3)*20*30*(.0047*.8+.00008*.6))
    def test_efficiency(self): self.assertAlmostEqual(current_from_power(2300,230,efficiency=.8,demand=.9),11.25)
    def test_energy(self): self.assertEqual(fault_energy(1000,.1),100000)
    def test_energy_limit(self):
        with self.assertRaises(ValueError): fault_energy(1000,6)
    def test_bad_factor(self):
        with self.assertRaises(ValueError): replace(self.p,correction_factors=(1.1,))
    def test_rank(self): self.assertEqual(rank([replace(self.c,ampacity_a=10,area_mm2=2.5),self.c],self.p)[0]['area_mm2'],4)
    def test_csv(self): self.assertEqual(len(read_catalog(Path(__file__).resolve().parents[1]/'examples/synthetic_catalog.csv')),3)
    def test_nan(self):
        with self.assertRaises(ValueError): replace(self.c,ampacity_a=float('nan'))
    def test_missing_minimum(self): self.assertEqual(screen(self.c,replace(self.p,min_area_mm2=0))['checks']['minimum_area'],'unknown')
