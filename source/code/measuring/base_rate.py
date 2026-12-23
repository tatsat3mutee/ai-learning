# region base
people = 100_000
for rate in (0.20, 0.02, 0.001):
    sick = people * rate; well = people - sick
    true_alarm, false_alarm = sick * 0.95, well * 0.05           # catches 95%, wrong on 5% of the rest
    print(f"{rate:>5.1%} have it: {true_alarm + false_alarm:>7,.0f} alarms, {true_alarm / (true_alarm + false_alarm):.0%} of them real")
# endregion
