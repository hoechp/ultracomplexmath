"""Draw the actual start, path and end of the focus experiment as a static SVG."""

import math
from fractions import Fraction

from examples.loop_model import ZETA, exact_step, position


def _polyline(points) -> str:
    return " ".join(f"{x:.2f},{y:.2f}" for x, y in points)


def _ellipse(x: int, step: int, label: str) -> str:
    _, z = exact_step("right", Fraction(step))
    (plus, _), (minus, _) = z.channels()
    focus = plus * minus.conjugate()
    scale = 88
    fx = scale * float(focus.real)
    fy = -scale * float(focus.imag)
    share = 100 * float(position(z).real)
    angles = [math.tau * k / 144 for k in range(145)]
    trace = _polyline(
        (
            scale * (float(ZETA.real) * math.cos(t) + float(ZETA.i) * math.sin(t)),
            -scale * math.sin(t),
        )
        for t in angles
    )
    return f"""<g transform="translate({x} 187)">
  <text y="-140" fill="#b3d5ce" font-size="17" letter-spacing="2">{label}</text>
  <g fill="none">
    <circle r="110" stroke="#54817f" stroke-dasharray="4 6"/>
    <path d="M-125 0H125M0 -111V111" stroke="#34595c"/>
    <polyline points="{trace}" stroke="#80e6d5" stroke-width="4"/>
    <path d="M{fx} {fy}L{-fx} {-fy}" stroke="#a8c9c4" stroke-dasharray="4 4"/>
    <path d="M{fx} {fy}V120" stroke="#ffd483" stroke-width="1.5" stroke-dasharray="4 5"/>
    <path d="M-110 120H110" stroke="#517b7c" stroke-width="3"/>
    <path d="M{fx} 120H110" stroke="#ffd483" stroke-width="5"/>
  </g>
  <circle cx="{-fx}" cy="{-fy}" r="6.5" fill="#0c3034" stroke="#e8f3ec" stroke-width="2.5"/>
  <circle cx="{fx}" cy="{fy}" r="9" fill="#ffd483" stroke="#0c3034" stroke-width="2.5"/>
  <text y="165" fill="#ffd483" font-size="28" font-weight="700">{share:g}%</text>
</g>"""


def illustration() -> str:
    vertices = [exact_step("right", Fraction(k, 120))[0] for k in range(121)]
    loop = _polyline((91 * float(z.real), -91 * float(z.i)) for z in vertices)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1060 390" role="img" aria-labelledby="heading info">
<title id="heading">A marked focus after one loop</title>
<desc id="info">The path surrounds +1 and misses −1. The same ellipse returns with the mark on the opposite focus, from 20 percent to 80 percent measured from the right edge.</desc>
<rect width="1060" height="390" rx="22" fill="#0c3034"/>
<g font-family="system-ui, sans-serif" text-anchor="middle">
{_ellipse(173, 0, "START")}
<g transform="translate(495 212)">
  <text x="35" y="-165" fill="#b3d5ce" font-size="17" letter-spacing="2">ONE LOOP</text>
  <path d="M-122 0H192M0 -132V82" stroke="#426768" fill="none"/>
  <polyline points="{loop}" fill="none" stroke="#80e6d5" stroke-width="4" stroke-linejoin="round"/>
  <circle cx="-31.85" cy="-65.52" r="7" fill="#ffd483" stroke="#0c3034" stroke-width="2"/>
  <g fill="#0c3034" stroke="#ff9a79" stroke-width="3">
    <circle cx="-91" r="6"/><circle cx="91" r="6"/>
  </g>
  <g fill="#ffb293" font-size="20"><text x="-91" y="30">−1</text><text x="91" y="30">+1</text></g>
  <text x="35" y="138" fill="#c6dfda" font-size="20">around +1</text>
</g>
<path d="M312 187h39m-9 -9 9 9-9 9 M709 187h39m-9 -9 9 9-9 9" fill="none" stroke="#80e6d5" stroke-width="2.6"/>
{_ellipse(887, 1, "RETURN")}
</g>
</svg>
"""
