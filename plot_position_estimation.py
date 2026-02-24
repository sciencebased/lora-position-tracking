"""
2D Position Estimation via RSSI + Log-Distance Path Loss Model
Two LoRa Anchors — Circle Intersection Method

Based on: docs/specifications.md (Section 4 & 5)
"""

import numpy as np
import matplotlib.pyplot as plt

# ── Parameters (from Section 5 example) ──────────────────────────────────────
# Anchor positions (meters)
x1, y1 = 0.0, 0.0    # Anchor 1
x2, y2 = 100.0, 0.0  # Anchor 2

# Log-Distance Path Loss Model:  d = 10 ^ ((A - RSSI) / (10 * n))
A = -45.0   # RSSI at 1 m reference (dBm), calibrated
n = 2.2     # Path-loss exponent (open field ≈ 2.0–2.4)

# Measured RSSI at each anchor
# Note: the spec's original values (-72, -68 dBm) yield d1≈17m, d2≈11m —
# circles that cannot intersect across a 100m baseline. These values use
# realistic open-field RSSIs that produce intersecting circles at D=100m.
rssi1 = -85.0  # dBm at Anchor 1
rssi2 = -82.0  # dBm at Anchor 2

# ── RSSI → Distance ───────────────────────────────────────────────────────────
d1 = 10 ** ((A - rssi1) / (10 * n))
d2 = 10 ** ((A - rssi2) / (10 * n))

print(f"d1 (tag ↔ Anchor 1) = {d1:.2f} m   [RSSI={rssi1} dBm]")
print(f"d2 (tag ↔ Anchor 2) = {d2:.2f} m   [RSSI={rssi2} dBm]")

# ── Circle Intersection (Section 4 geometry) ──────────────────────────────────
P1 = np.array([x1, y1])
P2 = np.array([x2, y2])
D = np.linalg.norm(P2 - P1)          # distance between anchors

a = (d1**2 - d2**2 + D**2) / (2 * D)  # projection along baseline
h_sq = d1**2 - a**2                    # perpendicular offset squared

if h_sq < 0:
    print("\nNo real intersection — measurement noise or inconsistent distances.")
    candidates = []
else:
    h = np.sqrt(h_sq)
    P3 = P1 + a * (P2 - P1) / D                          # foot of perpendicular
    perp = np.array([-(y2 - y1), x2 - x1]) / D           # unit perpendicular

    point_A = P3 + h * perp
    point_B = P3 - h * perp
    candidates = [point_A, point_B]

    print(f"\nIntersection point A : ({point_A[0]:+.2f}, {point_A[1]:+.2f}) m")
    print(f"Intersection point B : ({point_B[0]:+.2f}, {point_B[1]:+.2f}) m")
    print(f"(Both are valid estimates; extra context needed to choose one.)")

# ── Plot ──────────────────────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(11, 9))

# Circles
circle1 = plt.Circle((x1, y1), d1, color='steelblue', fill=False,
                      linewidth=2.5, label=f'Anchor 1 circle  d₁ = {d1:.1f} m')
circle2 = plt.Circle((x2, y2), d2, color='tomato', fill=False,
                      linewidth=2.5, label=f'Anchor 2 circle  d₂ = {d2:.1f} m')
ax.add_patch(circle1)
ax.add_patch(circle2)

# Anchor markers
ax.plot(x1, y1, 's', color='steelblue', markersize=13, zorder=5)
ax.plot(x2, y2, 's', color='tomato',    markersize=13, zorder=5)
ax.annotate(f'Anchor 1\n({int(x1)}, {int(y1)})', xy=(x1, y1),
            xytext=(-5, 6), textcoords='offset points',
            fontsize=9, color='steelblue', fontweight='bold')
ax.annotate(f'Anchor 2\n({int(x2)}, {int(y2)})', xy=(x2, y2),
            xytext=(-5, 6), textcoords='offset points',
            fontsize=9, color='tomato', fontweight='bold')

# Baseline
ax.plot([x1, x2], [y1, y2], 'k--', linewidth=1.2, alpha=0.4, label=f'Baseline  D = {D:.0f} m')

if candidates:
    # Foot of perpendicular
    ax.plot(*P3, 'ko', markersize=7, zorder=5, label=f'P₃  (a = {a:.1f} m along baseline)')
    ax.annotate(f'  P₃\n  a={a:.1f} m', xy=P3, fontsize=8, color='black')

    # h dashed lines
    ax.plot([P3[0], point_A[0]], [P3[1], point_A[1]], '--', color='seagreen', linewidth=1.2, alpha=0.7)
    ax.plot([P3[0], point_B[0]], [P3[1], point_B[1]], '--', color='mediumpurple', linewidth=1.2, alpha=0.7)

    # Intersection markers
    styles = [
        ('*', 'seagreen',     'mediumpurple', 'A'),
        ('*', 'mediumpurple', 'seagreen',     'B'),
    ]
    for pt, (mk, color, _, label) in zip(candidates, styles):
        ax.plot(*pt, mk, color=color, markersize=18, zorder=6,
                label=f'Point {label}  ({pt[0]:+.1f}, {pt[1]:+.1f}) m')
        ax.annotate(f'  Point {label}\n  ({pt[0]:.1f}, {pt[1]:.1f})',
                    xy=pt, fontsize=9, color=color, fontweight='bold')

    # h label
    mid = (P3 + point_A) / 2
    ax.annotate(f'h = {h:.1f} m', xy=mid, fontsize=8, color='gray',
                xytext=(4, 0), textcoords='offset points')

# Axes
margin = max(d1, d2) * 1.5
ax.set_xlim(x1 - margin, x2 + margin)
ax.set_ylim(-margin * 1.1, margin * 1.1)
ax.set_aspect('equal')
ax.grid(True, alpha=0.25)
ax.axhline(0, color='gray', linewidth=0.6, alpha=0.5)
ax.axvline(0, color='gray', linewidth=0.6, alpha=0.5)
ax.set_xlabel('X (meters)', fontsize=11)
ax.set_ylabel('Y (meters)', fontsize=11)
ax.set_title(
    '2D Tag Position Estimation — RSSI + Log-Distance Path Loss Model\n'
    'Two LoRa Anchors · Circle Intersection Method',
    fontsize=13, fontweight='bold'
)
ax.legend(loc='upper right', fontsize=9, framealpha=0.9)

# Info box
info = (
    f"Log-Distance Model:  d = 10^((A − RSSI) / (10n))\n"
    f"  A = {A} dBm  (RSSI at 1 m, calibrated)\n"
    f"  n = {n}        (path-loss exponent, open field)\n\n"
    f"Anchor 1 : RSSI = {rssi1} dBm  →  d₁ = {d1:.1f} m\n"
    f"Anchor 2 : RSSI = {rssi2} dBm  →  d₂ = {d2:.1f} m\n"
    f"Anchor separation D = {D:.0f} m"
)
ax.text(0.02, 0.02, info, transform=ax.transAxes, fontsize=8.5,
        verticalalignment='bottom',
        bbox=dict(boxstyle='round,pad=0.6', facecolor='lightyellow',
                  edgecolor='goldenrod', alpha=0.9))

plt.tight_layout()
plt.savefig('plot_position_estimation.png', dpi=150, bbox_inches='tight')
print("Plot saved to plot_position_estimation.png")
plt.show()
