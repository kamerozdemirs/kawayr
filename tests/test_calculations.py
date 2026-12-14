import unittest
from math import sqrt
from kawayr import load_current, resistance_ohm_per_m, evaluate, select_by_voltage_drop

class CableTests(unittest.TestCase):
    def test_single_current(self): self.assertAlmostEqual(load_current(2300,230),10)
    def test_three_current(self): self.assertAlmostEqual(load_current(12000,400,'three',0.8),12000/(sqrt(3)*400*0.8))
    def test_dc_current(self): self.assertEqual(load_current(120,12,'dc'),10)
    def test_resistance(self): self.assertAlmostEqual(resistance_ohm_per_m(2,'copper',20),0.00862)
    def test_temperature(self): self.assertGreater(resistance_ohm_per_m(2,'copper',70),resistance_ohm_per_m(2,'copper',20))
    def test_aluminium(self): self.assertGreater(resistance_ohm_per_m(2,'aluminium',20),resistance_ohm_per_m(2,'copper',20))
    def test_single_drop(self):
        a=evaluate(2,10,230,20,temperature_c=20)
        self.assertAlmostEqual(a.drop_v,3.448)
        self.assertAlmostEqual(a.conductor_loss_w,34.48)
    def test_three_drop(self):
        a=evaluate(10,20,400,50,system='three',temperature_c=20,power_factor=.8,reactance_ohm_per_km=.08)
        self.assertAlmostEqual(a.drop_v,sqrt(3)*20*50*(.001724*.8+.00008*.6))
        self.assertAlmostEqual(a.conductor_loss_w,3*20**2*.001724*50)
    def test_zero_length(self): self.assertEqual(evaluate(2,10,230,0).drop_v,0)
    def test_select(self):
        a=select_by_voltage_drop(5000/230,230,30)
        self.assertEqual(a.area_mm2,4)
        self.assertFalse(evaluate(2.5,5000/230,230,30).within_drop_limit)
    def test_no_candidate(self): self.assertIsNone(select_by_voltage_drop(1000,12,10000))
    def test_bad_input(self):
        for fn,args in [(load_current,(1,0)),(load_current,(-1,230)),(load_current,(1,230,'dc',.8)),(resistance_ohm_per_m,(0,)),(evaluate,(2,10,230,-1)),(evaluate,(2,float('nan'),230,20))]:
            with self.subTest(args=args), self.assertRaises(ValueError): fn(*args)
    def test_dc_reactance(self):
        with self.assertRaises(ValueError): evaluate(2,10,12,5,system='dc',reactance_ohm_per_km=.1)

if __name__ == '__main__': unittest.main()
