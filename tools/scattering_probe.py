"""Independent 90-digit transfer product. Install mpmath separately for this probe."""

import json
from itertools import product

from examples.scattering import coating_scattering

PAIR = tuple((index, 550 / (4 * index)) for index in (1.45, 3.4))


def reference(wavelength, angle, polarization, pairs):
    """Multiply full transfer matrices and differentiate just the first matrix."""
    from mpmath import mp

    with mp.workdps(90):
        z = mp.sin(mp.pi * angle / 180)

        def admittance(index):
            n = mp.mpf(index)
            kz = mp.sqrt(n * n - z * z)
            return kz if polarization == "s" else n * n / kz

        start = admittance(1)
        end = admittance(1.52)
        transfer = mp.eye(2)
        for k, (index, thickness) in enumerate(PAIR * pairs):
            q = admittance(index)
            kz = mp.sqrt(mp.mpf(index) ** 2 - z**2)
            delta = 2 * mp.pi * kz * mp.mpf(thickness) / wavelength
            c, s = mp.cos(delta), mp.sin(delta)
            layer = mp.matrix([[c, 1j * q * s], [1j * s / q, c]])
            transfer = transfer * layer
            if k == 0:
                derivative = delta * mp.matrix([[-s, 1j * q * c], [1j * c / q, -s]])
            else:
                derivative = derivative * layer
        assert abs(mp.det(transfer) - 1) < mp.mpf("1e-49")
        h, e = transfer * mp.matrix([end, 1])
        dh, de = derivative * mp.matrix([end, 1])
        denom = start * e + h
        r = (start * e - h) / denom
        t = 2 * start / denom
        dr = (start * de - dh - r * (start * de + dh)) / denom
        dt = -t * (start * de + dh) / denom
        power = end * abs(t) ** 2 / start
        slope = end * 2 * mp.re(dt * mp.conj(t)) / start
        assert abs(abs(r) ** 2 + power - 1) < mp.mpf("1e-60")
        assert abs(2 * mp.re(dr * mp.conj(r)) + slope) < mp.mpf("1e-60")
        return complex(r), complex(t), complex(dr), complex(dt), float(power), float(slope)


def check():
    if not __debug__:
        raise RuntimeError("Run without -O to retain probe assertions")
    worst = [0.0] * 6
    count = 0
    for wavelength, angle, pol, pairs in product((500, 530, 550), (0, 35), "sp", range(10, 31)):
        r, t, dr, dt, power, slope = reference(wavelength, angle, pol, pairs)
        result = coating_scattering(wavelength, angle, polarization=pol, layers=PAIR * pairs)
        a = result.amplitudes
        value = result.transmittance
        errors = (
            abs(a.reflection.channels()[0][0] - r),
            abs(a.transmission.channels()[0][0] - t) / abs(t),
            abs(a.reflection.channels()[0][1] - dr),
            abs(a.transmission.channels()[0][1] - dt) / abs(t),
            abs(value.real - power) / power,
            abs(value.eps - slope) / power,
        )
        assert max(errors) < 3e-12, (wavelength, angle, pol, pairs, errors)
        worst = [max(x, y) for x, y in zip(worst, errors, strict=True)]
        count += 1
    return dict(
        cases=count,
        digits=90,
        pairs=[10, 30],
        wavelengths_nm=[500, 530, 550],
        angles_deg=[0, 35],
        polarization=["s", "p"],
        max_errors=dict(
            zip(("r", "t_over_t", "dr", "dt_over_t", "T_over_T", "dT_over_T"), worst, strict=True)
        ),
    )


if __name__ == "__main__":
    print(json.dumps(check(), indent=2))
