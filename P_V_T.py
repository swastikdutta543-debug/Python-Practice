import numpy as np
import matplotlib.pyplot as plt
from matplotlib import cm

# Normalized thermodynamic properties (Reduced-style scales for clean 3D visualization)
# Triple point: T_t = 0.5, P_t = 0.2
# Critical point: T_c = 1.0, P_c = 1.0, V_c = 1.0
T_t, P_t = 0.50, 0.20
T_c, P_c, V_c = 1.00, 1.00, 1.00

# Create a grid of Specific Volume (V) and Temperature (T)
V = np.linspace(0.35, 3.2, 200)
T = np.linspace(0.25, 1.15, 200)
V_grid, T_grid = np.meshgrid(V, T)
P_grid = np.zeros_like(V_grid)

for i in range(T_grid.shape[0]):
    for j in range(T_grid.shape[1]):
        v = V_grid[i, j]
        t = T_grid[i, j]
        
        if t < T_t:
            # --- BELOW TRIPLE POINT: Solid <-> Solid-Vapor Coexistence <-> Vapor ---
            # Sublimation pressure curve (Clausius-Clapeyron form)
            P_sub = P_t * np.exp(8.5 * (1.0 - T_t / t))
            v_solid = 0.42 + 0.04 * (t / T_t)
            v_vapor = 1.45 * (T_t / t) * (P_t / P_sub)**0.35
            
            if v <= v_solid:
                # Steeply rising Solid wall (low compressibility)
                P_grid[i, j] = P_sub + 14.0 * (v_solid - v)
            elif v < v_vapor:
                # Flat Solid-Vapor coexistence plateau (Sublimation region)
                P_grid[i, j] = P_sub
            else:
                # Vapor phase (Ideal/Real gas drop-off)
                P_grid[i, j] = P_sub * (v_vapor / v)
                
        elif t <= T_c:
            # --- BETWEEN TRIPLE AND CRITICAL POINT: Solid <-> Liquid <-> Vapor ---
            # Vapor pressure curve (Antoine/Clausius-Clapeyron form)
            P_vap = P_t + (P_c - P_t) * ((t - T_t) / (T_c - T_t))**1.8
            
            # Saturated liquid and vapor volumes forming the vapor dome
            dome_width = np.sqrt(max(0.0, 1.0 - ((t - T_t) / (T_c - T_t))**1.5))
            v_liq = V_c - 0.52 * dome_width
            v_vap = V_c + 1.35 * dome_width
            
            # Solid-Liquid coexistence plateau (Fusion/Melting)
            v_sol_melt = 0.44 + 0.02 * ((t - T_t) / (T_c - T_t))
            v_liq_melt = v_liq - 0.04
            
            if v <= v_sol_melt:
                # Solid region
                P_melt = P_vap + 0.15 + 18.0 * ((t - T_t) / (T_c - T_t))
                P_grid[i, j] = P_melt + 14.0 * (v_sol_melt - v)
            elif v < v_liq_melt:
                # Solid-Liquid coexistence shelf
                P_melt = P_vap + 0.15 + 18.0 * ((t - T_t) / (T_c - T_t))
                P_grid[i, j] = P_melt
            elif v <= v_liq:
                # Compressed Liquid wall
                P_melt = P_vap + 0.15 + 18.0 * ((t - T_t) / (T_c - T_t))
                frac = (v_liq - v) / max(1e-5, (v_liq - v_liq_melt))
                P_grid[i, j] = P_vap + frac * (P_melt - P_vap)
            elif v < v_vap:
                # Flat Liquid-Vapor coexistence dome
                P_grid[i, j] = P_vap
            else:
                # Superheated Vapor region
                P_grid[i, j] = P_vap * (v_vap / v)
                
        else:
            # --- ABOVE CRITICAL POINT: Supercritical Fluid / Solid at high P ---
            v_sol_high = 0.46
            if v <= v_sol_high:
                P_grid[i, j] = 2.8 + 15.0 * (v_sol_high - v)
            else:
                # Smooth supercritical isotherm (van der Waals-like monotonic decay)
                P_grid[i, j] = P_c * (t / T_c) * (V_c / v)**1.35

# Cap extreme pressures for clean visual scaling
P_grid = np.clip(P_grid, 0, 2.2)

# Plotting
fig = plt.figure(figsize=(11, 8))
ax = fig.add_subplot(111, projection='3d')

surf = ax.plot_surface(
    V_grid, T_grid, P_grid,
    cmap=cm.viridis,
    edgecolor='none',
    alpha=0.92,
    antialiased=True
)

# Highlight the Triple Line (T = T_t, P = P_t)
v_triple = np.linspace(0.45, 1.45, 50)
ax.plot(v_triple, np.full_like(v_triple, T_t), np.full_like(v_triple, P_t) + 0.015,
        color='red', linewidth=3, label='Triple Line (Solid-Liquid-Vapor)')

# Highlight the Critical Point
ax.scatter([V_c], [T_c], [P_c + 0.02], color='darkorange', s=80, zorder=10, label='Critical Point')

# Region Annotations
ax.text(0.40, 0.35, 1.40, 'SOLID', color='black', fontweight='bold', fontsize=10)
ax.text(0.85, 0.35, 0.12, 'SOLID + VAPOR\n(Sublimation)', color='darkred', fontweight='bold', fontsize=9)
ax.text(1.05, 0.72, 0.55, 'LIQUID + VAPOR', color='navy', fontweight='bold', fontsize=9)
ax.text(2.30, 0.75, 0.30, 'VAPOR', color='darkgreen', fontweight='bold', fontsize=10)

ax.set_xlabel('Specific Volume (V)', labelpad=10, fontweight='bold')
ax.set_ylabel('Temperature (T)', labelpad=10, fontweight='bold')
ax.set_zlabel('Pressure (P)', labelpad=10, fontweight='bold')
ax.set_title('3D P-V-T Phase Surface (Including Solid-to-Vapor Sublimation)', fontsize=13, fontweight='bold')
ax.view_init(elev=28, azim=-128)

fig.colorbar(surf, shrink=0.55, aspect=12, label='Pressure (P)')
ax.legend(loc='upper right')
plt.tight_layout()
plt.show()