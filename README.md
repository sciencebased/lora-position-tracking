# LoRa Position Estimation

**LoRa-based virtual fencing using RSSI position estimation — no GPS required.**

A low-cost approach to livestock monitoring and virtual fencing by estimating a tag's 2D position from **RSSI measurements** collected by just **two fixed LoRa anchors**. No GPS module on the animal. No per-tag satellite subscription.

---

## How It Works

Each LoRa tag periodically broadcasts a signal. Two fixed anchor stations receive it and record the **RSSI (Received Signal Strength Indicator)**. Using the **Log-Distance Path Loss Model**, each RSSI is converted into an estimated distance:

```
d = 10 ^ ( (A - RSSI) / (10 × n) )
```

| Symbol | Meaning |
|--------|---------|
| `d` | Estimated distance to anchor (meters) |
| `A` | RSSI at 1 m reference (dBm), calibrated on-site |
| `RSSI` | Measured signal strength at anchor (dBm) |
| `n` | Path-loss exponent (≈ 2.0–2.4 open field) |

With two distances, you draw two circles — one around each anchor. Their **intersection** gives the tag's estimated position.

```
(x - x₁)² + (y - y₁)² = d₁²
(x - x₂)² + (y - y₂)² = d₂²
```

Subtracting the equations collapses the system to a **line + circle**, solvable in closed form:

```
a = (d₁² - d₂² + D²) / (2D)
h = √(d₁² - a²)

Point A/B = P₃ ± h · perp_unit_vector
```

Two intersection points are returned. Ambiguity is resolved using prior position, known fence geometry, or a Kalman smoother.

---

## Position Estimation Plot

![Position estimation plot](plot_position_estimation.png)

> Anchors at `(0, 0)` and `(100, 0)` m · `A = −45 dBm` · `n = 2.2`
> RSSI₁ = −85 dBm → d₁ ≈ 65.8 m | RSSI₂ = −82 dBm → d₂ ≈ 48.1 m

The two star markers are the candidate tag positions `(60.1, ±26.8) m`. Additional context (e.g. which side of a fence the animal was last seen) picks the correct one.

---

## Repo Structure

```
lora-position-estimation/
├── docs/
│   └── specifications.md        # Full method write-up & math derivation
├── plot_position_estimation.py  # 2D position estimation visualizer
├── plot_position_estimation.png # Output plot (auto-generated)
└── README.md
```

---

## Quickstart

```bash
# Install dependencies
pip install numpy matplotlib

# Run the position estimation visualizer
python plot_position_estimation.py
```

The script prints the computed distances and intersection coordinates to stdout, then renders and saves the plot as `plot_position_estimation.png`.

---

## Virtual Fencing Use Cases

| Scenario | Feasibility |
|----------|-------------|
| Zone entry / boundary crossing alert | Excellent |
| Corridor direction detection | Good |
| Pasture-side disambiguation | Good (with prior position) |
| Map-grade coordinate tracking | Not suitable — use GPS |

> If your goal is *"did the animal cross the fence?"* rather than *"give me GPS coordinates"*, this method is often exactly the right tradeoff.

---

## Accuracy Expectations (Open Field)

- **Path-loss exponent `n`:** 2.0–2.4 for line-of-sight; up to 3.0+ with vegetation
- **RSSI noise sources:** antenna orientation, animal body absorption, ground reflection, multipath, humidity
- **Practical target:** zone detection and boundary awareness, not centimeter precision
- **Tip:** calibrate `A` and `n` on-site at known distances (5 m, 10 m, 20 m, 50 m…)

---

## Why Not GPS?

| | GPS per tag | LoRa RSSI anchors |
|--|-------------|-------------------|
| Tag cost | Higher (GNSS module) | Low (LoRa only) |
| Power draw | High | Very low |
| Infrastructure | None | 2+ fixed anchors |
| Cost scaling | Linear per tag | Fixed infra + cheap tags |
| Precision | High | Approximate |

For herds of 10, 50, or 500 animals — the anchor cost is shared across all of them.

---

## References & Further Reading

- `docs/specifications.md` — full derivation, numerical example, practical tips, and limitations
- Log-Distance Path Loss Model — standard wireless propagation model
- Circle–circle intersection geometry — standard computational geometry
