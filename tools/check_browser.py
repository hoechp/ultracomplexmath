"""Optional Playwright test of the shipped HTML, including the actual displayed digits."""

import argparse
import math
from fractions import Fraction
from itertools import product
from pathlib import Path

from examples._labs import LABS, ROOT
from examples.loop_model import PATHS, STEPS, D, exact_step, position, wave_turns
from ultracomplexmath import EPS, J

SAMPLES = """([name,shift,method]) => {
  const el=id=>document.getElementById(id);
  document.querySelector('[data-path="'+name+'"]').click();
  el('shift').value=shift;
  el('shift').dispatchEvent(new Event('input'));
  el('method').value=method;
  el('method').dispatchEvent(new Event('change'));
  const num=s=>parseFloat(s.replace('−','-'));
  return Array.from({length:241}, (_,i)=>{
    el('scrub').value=i;
    el('scrub').dispatchEvent(new Event('input'));
    return [num(el('share').textContent)/100,num(el('rate').textContent),
      ...[...el('basis-grid').querySelectorAll('span')].map(e=>num(e.textContent))];
  });
}"""

WAVES = """() => {
  const el=id=>document.getElementById(id), output=[];
  for(let z=0;z<=24;++z) for(let t=0;t<=48;++t){
    el('depth').value=z;el('clock').value=t;
    el('clock').dispatchEvent(new Event('input'));
    output.push(el('wave-result').textContent);
  }
  return output;
}"""


def check_focus(page) -> None:
    total = 0
    for name in PATHS:
        exact = [exact_step(name, Fraction(k, STEPS)) for k in range(STEPS + 1)]
        for shift in (-16, 0, 16):
            expected = []
            previous = None
            for z, root in exact:
                if shift:
                    u = z.approximate() - J + (shift / 256 + EPS) * D.approximate()
                    previous = u.polar(previous=previous)
                    value = previous.root()
                    a, b = complex(value.real, value.i), complex(value.j, value.ij)
                    da, db = complex(value.eps, value.eps_i), complex(value.eps_j, value.eps_ij)
                    norm = abs(a) ** 2 + abs(b) ** 2
                    share = abs(b) ** 2 / norm
                    rate = (
                        2
                        * ((1 - share) * db * b.conjugate() - share * da * a.conjugate()).real
                        / norm
                    )
                else:
                    value = root.approximate()
                    reading = position(root)
                    share, rate = float(reading.real), float(reading.eps)
                expected.append((share, rate, *value))
            for method in ("time", "analyzers"):
                rows = page.evaluate(SAMPLES, [name, shift, method])
                for i, (row, want) in enumerate(zip(rows, expected, strict=True)):
                    for col, (a, b) in enumerate(zip(row, want, strict=True)):
                        delta = 0.0005 if col == 1 else 0.00005
                        assert abs(a - b) <= delta + 1e-12, (name, shift, method, i, col, a, b)
                        total += 1
    print(f"Checked {total} displayed readings and coefficients.")
    page.locator('[data-path="right"]').click()
    page.locator("#unshift").click()
    page.locator("#sampling summary").click()
    page.locator("#density").select_option("2")
    page.locator("#finish").click()
    assert "Sparse tracking missed" in page.locator("#verdict").inner_text()
    assert "Continued root 80%" in page.locator("#sparse").inner_text()
    outputs = page.evaluate(WAVES)
    for (z, t), answer in zip(product(range(25), range(49)), outputs, strict=True):
        try:
            turns = wave_turns(z * math.pi / 24, t * math.pi / 24)
        except ValueError:
            assert answer.startswith("A zero lies on the circle")
        else:
            assert answer.startswith(f"Turns {turns}.")
    print(f"Checked {len(outputs)} space-time settings including singular paths.")


def check_polarizers(page) -> None:
    def scan():
        return page.evaluate("""() => {
          const el = id => document.getElementById(id);
          const slider = el('phase-scan');
          return Array.from({length: 121}, (_, i) => {
            slider.value = i;
            slider.dispatchEvent(new Event('input'));
            return ['scan-value', 'meter-a', 'meter-b', 'measurement-result'].map(
                id => el(id).textContent);
          });
        }""")

    def readings(text):
        return [float(entry.split("°")[1]) for entry in text.split("·")]

    page.locator("#measurement summary").click()
    precision = page.locator("#meter-places")
    assert not precision.is_visible()
    for _, first, second, _ in scan():
        assert first == second and len(readings(first)) == 2

    page.locator("#diagonal").click()
    assert precision.is_visible() and precision.input_value() == "4"
    for places, ties in [(4, [30]), (3, [29, 30, 31])]:
        precision.select_option(str(places))
        observed = []
        for i, (angle, first, second, status) in enumerate(scan()):
            t = math.pi * i / 60
            assert angle.startswith(f"{i * 3}°")
            if first == second:
                observed.append(i)
            for text, y in ((first, math.sin(t)), (second, 1.0)):
                expected = [(2 + math.cos(t)) / 4, (2 - math.cos(t)) / 4, (2 + y) / 4]
                for value, reference in zip(readings(text), expected, strict=True):
                    assert abs(value - reference) <= 0.5 * 10**-places + 1e-14
            assert ("exactly" in status) == (i == 30)
            assert ("Rounding hides" in status) == (i != 30 and first == second)
            if i != 30:
                assert f"{(1 - math.sin(t)) / 4:.6f}" in status
        assert observed == ties, (places, observed)
    page.locator("#quarter").press("Enter")
    assert page.locator("#phase-scan").get_attribute("aria-valuetext") == "90 degrees"
    page.keyboard.press("ArrowLeft")
    assert page.locator("#phase-scan").get_attribute("aria-valuetext") == "87 degrees"
    assert "Rounding hides" in page.locator("#measurement-result").inner_text()
    page.locator("#phase-scan").press("Home")
    page.locator("#diagonal").click()
    assert not precision.is_visible()
    assert page.locator("#meter-a").inner_text() == page.locator("#meter-b").inner_text()
    page.locator("#diagonal").click()
    print("Checked all 121 angles with two polarizers and both display resolutions with three.")


def check_editor_draft(page) -> None:
    # Insert a draft in the same task as the open action, before the queued toggle.
    draft = "0,0\n1,1\n2,0"
    page.evaluate(
        """async draft => {
          const editor = document.querySelector('#coordinate-editor');
          const input = document.querySelector('#points');
          const toggle = () => new Promise(resolve => {
            editor.addEventListener('toggle', () => resolve(), {once: true});
            editor.querySelector('summary').click();
          });
          const opened = toggle();
          input.value = draft;
          input.dispatchEvent(new Event('input', {bubbles: true}));
          await opened;
          if (input.value !== draft) throw new Error('Opening replaced the draft');
          await toggle();
          await toggle();
        }""",
        draft,
    )
    assert page.locator("#points").input_value() == draft
    page.locator("#read-path").press("Enter")
    assert page.locator("#points").input_value() == ""


def check_controls(page) -> None:
    def text(selector):
        return page.locator("#" + selector).inner_text()

    page.locator("#variation").click()
    assert text("rate") == "off"
    assert page.locator("#basis-grid span").all_inner_texts()[4:] == ["0.0000"] * 4
    page.locator("#variation").click()
    check_polarizers(page)
    assert text("meter-a") != text("meter-b")
    assert "25%" in text("offset-result")
    page.locator("#background").press("Home")
    assert "20%" in text("offset-result")
    page.locator("#mixing summary").click()
    assert text("power-minus").startswith("0%")
    page.locator("#exchange").select_option("swap")
    assert text("power-minus").startswith("50%") and "0.7854" in text("power-minus")
    page.locator("#seed").click()
    assert text("power-minus").startswith("50%") and "seed off" in text("power-minus")
    page.locator("#wave-view").select_option("plus")
    assert not page.locator("#view-minus").is_visible()
    page.locator("#wave-view").select_option("both")
    assert page.locator("#view-minus").is_visible()
    plane = page.locator("#plane")
    plane.press("ArrowRight")
    plane.press("Enter")
    assert "cursor (0.1, 0)" in text("vertex-count")
    plane.press("Backspace")
    assert text("vertex-count").startswith("0 vertices")
    check_editor_draft(page)
    for line, valid in [
        ("0,0\n1,1\n2,0", False),
        ("0,0\n1,1\n2,0\n1,-1", True),
    ]:
        page.locator("#points").fill(line)
        page.locator("#apply-path").press("Enter")
        page.locator("#guess").select_option(label="−j")
        page.locator("#close").press("Enter")
        assert text("result").startswith("Correct." if valid else "The path touches"), (
            text("result"),
            text("editor-status"),
        )
    page.locator("#points").fill("0,0\n1,2.4\n2,0")
    page.locator("#apply-path").press("Enter")
    assert "line 2" in text("editor-status")
    assert text("result").startswith("Correct.")
    for width in (320, 390, 1366):
        page.set_viewport_size({"width": width, "height": 850})
        assert page.evaluate("document.documentElement.scrollWidth") <= width
    print("Checked projections, exchange, seed removal and keyboard path editing.")


def check_holdout(page) -> None:
    for choice, drift, expected in (
        ("1", "1", "85.94%"),
        ("0", "1", "4.82%"),
        ("0", "0", "4.31%"),
        ("1", "0", "4.58%"),
    ):
        page.locator("#holdout-choice").select_option(choice)
        page.locator("#holdout-drift").select_option(drift)
        assert page.locator("#holdout-metrics strong").last.text_content() == expected
        assert "5.37537" in page.locator("#holdout-alias").text_content()
        assert page.locator("#holdout-bars p").count() == 2
    print("Checked both held-out readings with and without second-layer drift")


def main() -> None:
    from playwright.sync_api import sync_playwright

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--browser", type=Path, help="existing Chromium or Chrome executable")
    parser.add_argument("--gallery", type=Path, default=ROOT / "docs/gallery")
    args = parser.parse_args()
    errors = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(
            executable_path=args.browser, headless=True, args=["--mute-audio"]
        )
        page = browser.new_page(offline=True)
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
        for width in (320, 390, 1366):
            page.set_viewport_size({"width": width, "height": 850})
            for name in ("index", *LABS):
                page.goto((args.gallery / f"{name}.html").resolve().as_uri())
                assert page.evaluate("document.documentElement.scrollWidth") <= width, (name, width)
        page.goto((args.gallery / "field-loops.html").resolve().as_uri())
        check_focus(page)
        check_controls(page)
        page.goto((args.gallery / "impact-lab.html").resolve().as_uri())
        check_holdout(page)
        page.goto((args.gallery / "lab.html").resolve().as_uri())
        page.locator("#play").click()
        page.wait_for_function("document.getElementById('time').value !== '0'")
        page.locator("#play").click()
        assert page.evaluate("animation === 0 && !playing")
        browser.close()
    assert not errors, errors


if __name__ == "__main__":
    main()
