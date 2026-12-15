(() => {
  const plan = DATA.measurement;
  const setting = $('holdout-choice'), drift = $('holdout-drift');
  function show() {
    const run = plan.outcomes[Number(drift.value)];
    const index = Number(setting.value), check = run.checks[index];
    const fraction = row => (100 * row.flagged / run.samples).toFixed(2) + '%';
    metrics('holdout-metrics', [
      [(100 * run.first_fit).toFixed(3) + '%', 'Fitted first thickness without noise'],
      [Math.abs(check.noiseless).toFixed(3) + ' SD', 'Prediction error without noise'],
      [fraction(check), run.second === 1 ? 'False alarms' : 'Flagged trials']
    ]);
    const bars = run.checks.map((row,i) => {
      const box = document.createElement('div'), label = document.createElement('p');
      const track = document.createElement('div'), fill = document.createElement('div');
      label.textContent = `${row.setting[0]} nm · ${row.setting[1]}° · s   —   ${row.flagged.toLocaleString('en-US')} of ${run.samples.toLocaleString('en-US')} flagged`;
      label.style.color = i === index ? 'var(--fg)' : 'var(--muted)';
      track.style.cssText = 'background:var(--line);border-radius:8px;overflow:hidden';
      fill.style.cssText = 'height:10px;border-radius:8px';
      fill.style.width = fraction(row);
      fill.style.background = i === index ? 'var(--cyan)' : 'var(--muted)';
      track.append(fill); box.append(label,track);
      return box;
    });
    $('holdout-bars').replaceChildren(...bars);
    $('holdout-reading').textContent = run.second === 1
      ? 'With no change, a flag is a false alarm. Switch to 101% to see how much the choice matters.'
      : (index === 0 ? 'This reading is almost blind to the error. Try 500 nm at 60°.' : 'The first two readings absorb much of the drift. This third one still sees it.');
    const pair = plan.alias[2+index];
    const delta = Math.abs(pair[3]-pair[4]);
    $('holdout-alias').textContent = `A first scale of 1.05 with offset 0.001 and a scale of ${plan.alternative[0].toFixed(5)} with offset ${plan.alternative[1].toFixed(7)} agree at both fitting points. At the selected third setting the readings are ${pair[3].toFixed(6)} and ${pair[4].toFixed(6)}, a difference of ${(delta/plan.sigma).toFixed(1)} single-reading noise levels.`;
  }
  setting.addEventListener('change',show);
  drift.addEventListener('change',show);
  show();
})();
