#!/usr/bin/env bash
# Richness readout — run after ~20 generations to get the four numbers.
# Usage: bash docs/analysis/richness_readout.sh [logfile]
# Default logfile: pipeline.log in project root

LOG="${1:-pipeline.log}"

echo "=== Richness Readout ==="
grep '📊 Richness metrics' "$LOG" | \
  python3 -c "
import sys, re

lines = sys.stdin.readlines()
n = len(lines)
if n == 0:
    print('No richness metrics found in log.')
    sys.exit(0)

total_richness = 0
gate_rejections = 0
accept_best = 0
judge_pincer = 0
trajectories = []

for line in lines:
    # final_richness=NN%
    m = re.search(r'final_richness=([0-9.]+)%', line)
    if m:
        total_richness += float(m.group(1))

    # gate_rejections=N
    m = re.search(r'gate_rejections=([0-9]+)', line)
    if m and int(m.group(1)) > 0:
        gate_rejections += 1

    # judge_on_gate_pass=N  (pincer metric)
    m = re.search(r'judge_on_gate_pass=([0-9]+)', line)
    if m and int(m.group(1)) > 0:
        judge_pincer += 1

    # accept_via_best=True/False
    if 'accept_via_best=True' in line:
        accept_best += 1

    # trajectory
    m = re.search(r'trajectory=([0-9→]+)', line)
    if m:
        trajectories.append(m.group(1))

mean_richness   = total_richness / n
gate_reject_pct = 100 * gate_rejections / n
accept_best_pct = 100 * accept_best / n

judge_pincer_pct = 100 * judge_pincer / n

print(f'n                    = {n}')
print(f'mean_richness        = {mean_richness:.1f}%')
print(f'gate_rejection_rate  = {gate_reject_pct:.0f}%  ({gate_rejections}/{n} scenes hit gate)')
print(f'accept_best_rate     = {accept_best_pct:.0f}%  ({accept_best}/{n} scenes used best_candidate)')
print(f'judge_pincer_rate    = {judge_pincer_pct:.0f}%  ({judge_pincer}/{n} gate-pass scenes failed judge)')
print()
if judge_pincer_pct > 50:
    print('⚠️  PINCER CONFIRMED — rich scenes failing judge at high rate.')
    print('   Verify layout conventions landed; if yes, snippet library must be vertical-native.')
elif judge_pincer_pct > 20:
    print('🔶 Mild pincer — monitor next batch before acting.')
else:
    print('✅ Pincer not active — judge and gate not in conflict.')
print()
print('Decision table:')
if mean_richness > 20 and accept_best_pct < 30:
    print('  ✅ Richness UP + accept-best LOW → thesis confirmed, snippet harness next')
elif mean_richness > 20 and accept_best_pct >= 30:
    print('  ⚠️  Richness UP + accept-best HIGH → generator trying & failing, snippets jump queue')
else:
    flat_count = sum(1 for t in trajectories if len(set(t.split('→'))) <= 2)
    if flat_count > n * 0.5:
        print('  🔶 Richness FLAT + majority flat trajectories → likely gaming, check spot outputs')
    else:
        print('  🔴 Richness FLAT → capability injection not landing, prompt needs examples not instructions')
print()
print('Trajectories (climbing = genuine, flat at threshold = possible gaming):')
for t in trajectories[:10]:
    parts = [float(x) for x in t.split('→')]
    delta = parts[-1] - parts[0] if len(parts) > 1 else 0
    flag = '📈' if delta > 5 else ('➡️ ' if abs(delta) <= 5 else '📉')
    print(f'  {flag}  {t}')
if len(trajectories) > 10:
    print(f'  ... and {len(trajectories)-10} more')
"
