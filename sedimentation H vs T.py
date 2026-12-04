import matplotlib.pyplot as plt
import numpy as np

N = 32

def get_data(count):
    print(f"--- Enter {count} Data Points (Height vs Time) ---")
    print("Choose input method:")
    print("1. Enter one by one (e.g., 5 12.4) [Easiest to track]")
    print("2. Paste all 32 Time values, then all 32 Height values")
    choice = input("Enter 1 or 2: ").strip()

    t_list, h_list = [], []

    if choice == '1':
        print("\nType 'time height' (or 'time, height') for each point:")
        for i in range(1, count + 1):
            while True:
                try:
                    raw = input(f"Point {i:2d}/{count} (time, height): ")
                    parts = raw.replace(',', ' ').split()
                    if len(parts) != 2:
                        raise ValueError
                    t_list.append(float(parts[0]))
                    h_list.append(float(parts[1]))
                    break
                except ValueError:
                    print("   Invalid format. Enter two numbers, e.g., 10 45.5")
    else:
        for name, target in [("Time", t_list), ("Height", h_list)]:
            while True:
                raw = input(f"\nPaste all {count} {name} values (space or comma separated):\n")
                try:
                    vals = [float(x) for x in raw.replace(',', ' ').split()]
                    if len(vals) == count:
                        target.extend(vals)
                        break
                    print(f"   Expected {count} values, got {len(vals)}. Try again.")
                except ValueError:
                    print("   Invalid number found. Please paste numbers only.")

    return np.array(t_list), np.array(h_list)


# 1. Get the 32 points
t, h = get_data(N)

# 2. Detect slope changes
# Increase slope_tol (e.g., 0.05 or 0.1) if too many tangents appear due to lab noise
slope_tol = 0.05
seg_slopes = np.diff(h) / np.diff(t)
change_indices = [
    i for i in range(1, len(seg_slopes))
    if not np.isclose(seg_slopes[i], seg_slopes[i - 1], atol=slope_tol)
]

# Local tangent slope at each point
tangent_slopes = np.gradient(h, t)

# 3. Print a clear summary table in the terminal
print("\n" + "=" * 68)
print(f"{'ID':<5} | {'Time (t)':<12} | {'Height (h)':<12} | {'Slope (m)':<12} | {'Y-Intercept':<12}")
print("-" * 68)

results = []
for k, idx in enumerate(change_indices, start=1):
    tx, hy = t[idx], h[idx]
    m = tangent_slopes[idx]
    y_int = hy - m * tx
    results.append((k, tx, hy, m, y_int))
    print(f"P{k:<4} | {tx:<12.3f} | {hy:<12.3f} | {m:<12.4f} | {y_int:<12.3f}")

if not results:
    print("No significant slope changes found. Try lowering 'slope_tol'.")
print("=" * 68)

# 4. Plot with clear gridlines and numbered markers
fig, ax = plt.subplots(figsize=(13, 7))
ax.plot(t, h, marker='o', markersize=5, linewidth=1.8, color='navy', label='Height vs Time')

t_span = t.max() - t.min()
ext = 0.06 * t_span if t_span > 0 else 1.0

for k, tx, hy, m, y_int in results:
    # Draw tangent line from y-axis (t=0) through (tx, hy)
    t_line = np.array([0.0, tx + ext])
    h_line = m * (t_line - tx) + hy
    ax.plot(t_line, h_line, linestyle='--', linewidth=1.2, color='darkorange', alpha=0.85)

    # Mark and label the tangent point on the curve
    ax.plot(tx, hy, marker='o', color='red', markersize=7, zorder=5)
    ax.annotate(
        f'P{k} ({tx:.1f}, {hy:.1f})',
        xy=(tx, hy), xytext=(6, 6), textcoords='offset points',
        color='red', fontsize=8, fontweight='bold',
        bbox=dict(boxstyle='round,pad=0.2', fc='white', ec='none', alpha=0.7)
    )

    # Mark and label the y-axis intercept
    ax.plot(0, y_int, marker='D', color='green', markersize=7, zorder=6, clip_on=False)
    ax.annotate(
        f' Y{k}={y_int:.2f}',
        xy=(0, y_int), xytext=(5, 0), textcoords='offset points',
        color='green', va='center', fontsize=8, fontweight='bold',
        bbox=dict(boxstyle='round,pad=0.15', fc='white', ec='none', alpha=0.75)
    )

# Legend entries
if results:
    ax.plot([], [], linestyle='--', color='darkorange', label='Tangent Line')
    ax.plot([], [], marker='o', linestyle='None', color='red', label='Tangent Point (P)')
    ax.plot([], [], marker='D', linestyle='None', color='green', label='Y-Axis Intercept (Y)')

# Clear graph-sheet style gridlines
ax.axvline(0, color='black', linewidth=1.2)
ax.set_xlim(left=0)
ax.minorticks_on()
ax.grid(which='major', linestyle='-', linewidth=0.7, alpha=0.6)
ax.grid(which='minor', linestyle=':', linewidth=0.5, alpha=0.4)

ax.set_xlabel('Time', fontsize=11, fontweight='bold')
ax.set_ylabel('Height', fontsize=11, fontweight='bold')
ax.set_title('Height vs Time — Slope-Change Tangents & Y-Intercepts', fontsize=13, fontweight='bold')
ax.legend(loc='best')
plt.tight_layout()
plt.show()