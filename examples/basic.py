from kawayr import load_current, select_by_voltage_drop
current = load_current(5000, 230)
print('Voltage-drop-only candidate:', select_by_voltage_drop(current, 230, 30))
print('Not an installation recommendation.')
