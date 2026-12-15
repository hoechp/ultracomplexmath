"""Independent synthetic measurements and out-of-sample tests of the optical plan."""

import random

import numpy as np

from examples.engineering_inputs import LAYERS
from examples.engineering_references import coating_reference
from examples.measurement_plan import Setting, design, fit_offset, transfer

CONTROL = Setting(550, 0, "s")


def reading(setting, first, second, offset):
    """Scalar Fresnel recursion with a shared background, independent of the fit."""
    (n1, d1), (n2, d2) = LAYERS
    r = coating_reference(setting.wavelength, setting.angle, first, ((n1, d1), (n2, d2 * second)))
    return abs(r["sp".index(setting.polarization)]) ** 2 + offset


def other_solution(plan):
    """Two distinct parameter pairs with identical first and second readings."""
    obs = [reading(setting, 1.05, 1, 0.001) for setting in plan.fit]
    a, b = fit_offset(plan, *obs, bracket=(5.3753, 5.3754))
    return float(a), float(b)


def validate(plan, second, *, seed, samples=10000):
    """Fit the same two noisy observations for both held-out readings."""
    if type(samples) is not int or samples < 1:
        raise ValueError("Expected a positive sample count")
    rng = random.Random(seed)
    control = next(row for row in plan.checks if row.setting == CONTROL)
    checks = (control, plan.checks[0])
    settings = (*plan.fit, *(row.setting for row in checks))
    means = [reading(point, 1, second, 0.001) for point in settings]
    observations = [[rng.gauss(v, plan.sigma) for v in means] for _ in range(samples)]
    data = np.asarray([means, *observations]).T
    a, b = fit_offset(plan, data[0], data[1])
    residuals = []
    for check, obs in zip(checks, data[2:], strict=True):
        predicted = transfer(check.setting, a, trig=np) + b
        z = (obs - predicted) / check.predicted_sd
        residuals.append(
            dict(
                setting=list(check.setting),
                score=check.score,
                sd=check.predicted_sd,
                noiseless=float(z[0]),
                flagged=int(np.sum(abs(z[1:]) > 2)),
                mean=float(np.mean(z[1:])),
                spread=float(np.std(z[1:])),
            )
        )
    return dict(
        second=second,
        seed=seed,
        samples=samples,
        first_fit=float(a[0]),
        background_fit=float(b[0]),
        checks=residuals,
    )


def measurement_data():
    plan = design()
    other_a, other_b = other_solution(plan)
    alias = [
        [*s, reading(s, 1.05, 1, 0.001), reading(s, other_a, 1, other_b)]
        for s in (*plan.fit, CONTROL, plan.checks[0].setting)
    ]
    return dict(
        sigma=plan.sigma,
        fit=plan.fit,
        uncertainty=plan.thickness_sd,
        alternative=[other_a, other_b],
        alias=alias,
        outcomes=[validate(plan, 1, seed=63124), validate(plan, 1.01, seed=63125)],
        scores=[[*c.setting, c.score] for c in plan.checks],
    )


if __name__ == "__main__":
    import json

    print(json.dumps(measurement_data(), allow_nan=False, indent=2))
