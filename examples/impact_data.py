"""Collect the four engineering datasets separately from their presentation."""

from __future__ import annotations

import math
from dataclasses import asdict

import numpy as np

from examples.impact_models import (
    LAYERS,
    Circuit,
    coating_reference,
    coating_response,
    exact_circuit_audit,
    exact_damping_audit,
    fit_impedance,
    impedance_channels,
    impedance_reference,
    information,
    oscillator_path,
    oscillator_reference,
    synthetic_spectrum,
)
from examples.measurement_data import measurement_data
from ultracomplexmath import ONE


def optical_data(quick=False):
    wavelengths = np.linspace(400, 1000, 21 if quick else 41)
    scales = np.linspace(0.6, 1.6, 11 if quick else 21)
    angles = np.array([0, 15, 30, 45, 60, 75])
    values = np.empty((len(scales), len(angles), len(wavelengths), 4))
    reflection_error = energy_error = 0.0
    for k, scale in enumerate(scales):
        for a, angle in enumerate(angles):
            for n, wavelength in enumerate(wavelengths):
                response = coating_response(wavelength, angle, scale)
                (s, ds), (p, dp) = response.reflectance.channels()
                values[k, a, n] = s.real, p.real, ds.real, dp.real
                ref = coating_reference(wavelength, angle, scale)
                reflection_error = max(
                    reflection_error,
                    *(
                        abs(z - r)
                        for (z, _), r in zip(response.reflection.channels(), ref, strict=True)
                    ),
                )
                energy_error = max(
                    energy_error,
                    *(abs(x) for x in (response.reflectance + response.transmittance - ONE)),
                )
    # A stated, uniformly weighted design score, not an irradiance/PV-yield model.
    objective = values[:, (0, 2, 4), :, :2].mean(axis=(1, 2, 3))
    chosen = int(np.argmin(objective))
    nominal = int(np.argmin(abs(scales - 1)))
    bare = np.mean(
        [
            coating_response(w, a, layers=()).reflectance.real
            for w in wavelengths
            for a in (0, 30, 60)
        ]
    )
    shifted, predicted = [], []
    for w in wavelengths:
        r = coating_response(w, 45, scales[chosen]).reflectance
        shifted.append(coating_response(w, 45, scales[chosen] * 1.05).reflectance.real - r.real)
        predicted.append(0.05 * scales[chosen] * r.eps)
    return {
        "wavelengths": wavelengths,
        "scales": scales,
        "angles": angles,
        "values": values,
        "objective": objective,
        "chosen": chosen,
        "nominal": nominal,
        "shifted": np.array(shifted),
        "predicted": np.array(predicted),
        "report": {
            "layers_index_thickness_nm": LAYERS,
            "substrate_index": 1.52,
            "score": "arithmetic mean R over sampled 400–1000 nm, angles 0/30/60 degrees, s/p equally weighted",
            "wavelength_samples": len(wavelengths),
            "scale_samples": len(scales),
            "bare_mean_R": float(bare),
            "nominal_mean_R": float(objective[nominal]),
            "selected_mean_R": float(objective[chosen]),
            "selected_first_layer_scale": float(scales[chosen]),
            "max_complex_reflection_error_vs_fresnel": reflection_error,
            "max_energy_body_and_tangent_residual": energy_error,
            "plus_5_percent_max_prediction_error_in_R": float(
                max(abs(np.array(shifted) - predicted))
            ),
        },
    }


def circuit_data():
    fs = np.geomspace(0.01, 1e6, 65)
    observations, sigmas = synthetic_spectrum(fs)
    fit = fit_impedance(fs, observations, sigmas)
    model = fit["circuit"]
    responses = [impedance_channels(f, model) for f in fs]
    z = np.array([a[0] for a, _ in responses])
    derivatives = np.array([[a[1], b[1]] for a, b in responses])
    errors = np.array(
        [
            [
                abs(a[0] - impedance_reference(f, model)[0]),
                abs(a[1] - impedance_reference(f, model)[1]),
                abs(b[1] - impedance_reference(f, model)[2]),
            ]
            for f, (a, b) in zip(fs, responses, strict=True)
        ]
    )
    relative_errors = errors / np.array(
        [[abs(x) for x in impedance_reference(f, model)] for f in fs]
    )
    high = information(fs[-17:], model, sigmas[-17:])
    audit = exact_circuit_audit()
    return {
        "frequencies": fs,
        "observations": np.array(observations),
        "sigmas": np.array(sigmas),
        "fit": fit,
        "z": z,
        "derivatives": derivatives,
        "high": high,
        "report": {
            "truth": asdict(Circuit()),
            "fit": asdict(model),
            "synthetic_seed": 2317,
            "noise": "independent real/imag Gaussian sigma = 0.006 * abs(Z_truth)",
            "frequency_range_hz": [0.01, 1e6],
            "frequency_count": len(fs),
            "fit_converged": fit["converged"],
            "weighted_costs": fit["costs"],
            "reduced_chi_squared": fit["reduced_chi_squared"],
            "full_band_information": fit["information"],
            "high_band_information": high,
            "high_band_range_hz": [float(fs[-17]), float(fs[-1])],
            "max_relative_errors_Z_dlogRp_dlogRct": relative_errors.max(axis=0).tolist(),
            "max_absolute_errors_Z_dlogRp_dlogRct": errors.max(axis=0).tolist(),
            "exact_fixture_impedance_coefficients": [str(x) for x in audit["impedance"]],
            "exact_fixture_residual_zero_in_all_24_coefficients": all(
                not any(x) for x in audit["residual"]
            ),
        },
    }


def damping_data(quick=False):
    dampings = np.linspace(0.2, 1.8, 17)
    tau = np.arange(241) * 0.05
    values = np.array([oscillator_path(float(z), 0.05, 240) for z in dampings])
    errors, energy_errors = [], []
    for damping, rows in zip(dampings, values, strict=True):
        reference = np.array([oscillator_reference(t, damping) for t in tau])
        errors.append(float(np.max(abs(rows[:, :2] - reference))))
        q, v = rows[:, 0], rows[:, 1]
        energy_errors.append(
            float(
                np.max(
                    abs(
                        np.diff((q * q + v * v) / 2)
                        + 2 * damping * 0.05 * ((v[:-1] + v[1:]) / 2) ** 2
                    )
                )
            )
        )
    audit = exact_damping_audit()
    critical = int(np.argmin(abs(dampings - 1)))
    continuous_derivative = np.exp(-tau) * tau**3 / 3
    convergence = []
    for h in (0.2, 0.1, 0.05, 0.025):
        t = np.arange(round(12 / h) + 1) * h
        path = np.array(oscillator_path(1, h, len(t) - 1))
        ref = np.array([oscillator_reference(x, 1) for x in t])
        convergence.append([h, float(np.max(abs(path[:, :2] - ref)))])
    return {
        "dampings": dampings,
        "tau": tau,
        "values": values,
        "critical": critical,
        "continuous_derivative": continuous_derivative,
        "convergence": np.array(convergence),
        "stride": 4 if quick else 2,
        "report": {
            "dimensionless_step": 0.05,
            "steps": 240,
            "initial_state": [1, 0],
            "damping_range": [0.2, 1.8],
            "damping_count": len(dampings),
            "max_position_velocity_error_vs_continuous": max(errors),
            "max_discrete_energy_balance_residual": max(energy_errors),
            "max_critical_position_sensitivity_error_vs_continuous": float(
                max(abs(values[critical, :, 2] - continuous_derivative))
            ),
            "critical_convergence_step_max_error": convergence,
            "exact_dual_energy_residual_zero": not any(audit["energy_residual"]),
            "jordan_square_zero": audit["jordan_square_zero"],
            "epsilon_times_jordan_nonzero": audit["epsilon_times_jordan_nonzero"],
        },
    }


def formula_data():
    circuit, frequency = Circuit(), 8.0
    (_, u), (_, v) = impedance_channels(frequency, circuit)
    refs = impedance_reference(frequency, circuit)[1:]
    steps = np.logspace(-12, -1, 45)
    fd = []
    for h in steps:
        row = []
        for name, reference in zip(("rp", "rct"), refs, strict=True):
            parameters = asdict(circuit)
            parameters[name] *= math.exp(h)
            a = impedance_reference(frequency, Circuit(**parameters))[0]
            parameters = asdict(circuit)
            parameters[name] *= math.exp(-h)
            b = impedance_reference(frequency, Circuit(**parameters))[0]
            row.append(abs((a - b) / (2 * h) - reference) / abs(reference))
        fd.append(row)
    errors = [abs(x - r) / abs(r) for x, r in zip((u, v), refs, strict=True)]
    return {
        "steps": steps,
        "fd": np.array(fd),
        "ultra_errors": errors,
        "report": {
            "frequency_hz": frequency,
            "relative_Ultra_derivative_errors": errors,
            "complex_factorizations": 1,
            "current_internal_complex_solves": 3,
            "ordinary_equations_with_shared_body": 3,
            "claim": "fewer handwritten derivative equations; no speedup claim",
        },
    }


def serializable(value, rounded=False):
    if isinstance(value, np.ndarray):
        return serializable(value.tolist(), rounded)
    if isinstance(value, dict):
        return {key: serializable(v, rounded) for key, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [serializable(v, rounded) for v in value]
    if isinstance(value, (float, np.floating)):
        return float(f"{value:.7g}") if rounded else float(value)
    if isinstance(value, complex):
        return serializable([value.real, value.imag], rounded)
    return value


def engineering_data(optics, circuit, damping, formulas):
    stride = damping["stride"]
    payload = {
        "measurement": measurement_data(),
        "optics": {
            key: optics[key]
            for key in (
                "wavelengths",
                "scales",
                "angles",
                "values",
                "objective",
                "chosen",
                "nominal",
            )
        },
        "circuit": {
            key: circuit[key]
            for key in ("frequencies", "observations", "z", "derivatives", "report")
        },
        "damping": {
            "dampings": damping["dampings"],
            "tau": damping["tau"][::stride],
            "values": damping["values"][:, ::stride],
            "critical": damping["critical"],
        },
        "formulas": {key: formulas[key] for key in ("steps", "fd", "ultra_errors")},
    }
    return serializable(payload, rounded=True)
