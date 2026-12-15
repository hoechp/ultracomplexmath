"""Space-time examples independent of plotting and animation."""

from __future__ import annotations

import math

from ultracomplexmath import Ultra, UltraField, mobius_strip, torus

WAVE_FORMULA = (
    "exp(i*(1.6*x+0.6*y+0.4*z-(speed+eps)*omega1*t)+j*0.35+i*j*0.45)"
    "+0.8*exp(i*(-0.9*x+1.8*y-0.5*z-(speed+eps)*omega2*t)-j*0.2-i*j*0.25)"
)
TORUS_FORMULA = "exp(i*(2*u-3*v-t)+j*0.3*cos(u)+i*j*0.45*sin(v))*(1+eps*0.2*cos(u+v))"
MOBIUS_FORMULA = "exp(i*(2*u-t)+j*0.8*v*cos(u/2))*(1+eps*v*sin(u/2))"


def interference_field(speed=1.0):
    return UltraField.from_formula(
        WAVE_FORMULA,
        parameters={"speed": speed, "omega1": math.sqrt(3.08), "omega2": math.sqrt(4.3)},
        name="two plane waves",
    )


def surface_fields():
    ring, strip = torus(), mobius_strip()
    return (
        (ring, UltraField.from_formula(TORUS_FORMULA, space=ring.space)),
        (strip, UltraField.from_formula(MOBIUS_FORMULA, space=strip.space)),
    )


def wave_samples(size=121, *, time=1.2, z=0.0):
    import numpy as np

    axis = np.linspace(-5, 5, size)
    grid = interference_field().map(Ultra.abs2).slice(z=z, t=time).sample({"x": axis, "y": axis})
    a = grid.to_numpy()
    # Each measurement is named explicitly; no coefficient is a space axis.
    return axis, (
        a[..., 0] + a[..., 1],
        a[..., 0] - a[..., 1],
        a[..., 4] + a[..., 5],
        a[..., 4] - a[..., 5],
    )
