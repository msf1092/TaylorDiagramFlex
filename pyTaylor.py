# -*- coding: utf-8 -*-
"""
Created on Thu Jul 17 13:20:28 2025

@author: qdmofa
"""

import matplotlib.pyplot as plt
import numpy as np
import matplotlib.font_manager as fm



class TaylorDiagram:
    def __init__(self, ref_std, fig=None, rect=111, label='Reference', srange=(0, 1.5)): 
        # fig: Optional matplotlib figure. If not provided, a new one will be created.
        # rect: Location for subplot, default is 111 (single subplot).
        # label: Label for the reference point.
        # srange: Range of the radial axis as a fraction of the reference standard deviation.
        
        self.ref_std = ref_std
        self.srange = srange

        if fig is None:
            fig = plt.figure(figsize=(9/2.54, 6/2.54))
        self.fig = fig # Stores the figure object.
        self.ax = fig.add_subplot(rect, polar=True)
        # Adds a **polar subplot** to the figure. Polar plots are used to handle angles (like correlation coefficients transformed into angles).
        
        # Polar Plot Configuration: https://matplotlib.org/stable/gallery/pie_and_polar_charts/polar_demo.html
        self.ax.set_theta_direction(1) 
        # -1: Theta increases in the clockwise direction
        #  1: Theta increases in the counterclockwise direction
        self.ax.set_theta_offset(0 * np.pi / 2)
        # offset for the location of 0 in radians.
        self.ax.set_thetamin(0)
        self.ax.set_thetamax(60)
        
        # Correlation labels (convert to radians)
        # Define desired correlation coefficients
        correlations = np.array([1.0, 0.99, 0.95, 0.9, 0.80, 0.6, 0.4, 0.2, 0, -0.2, -0.4, -0.6, -0.8, -0.9, -0.95, -0.99, -1])
        angles = np.arccos(correlations)  # in radians
        # Manually draw theta grid lines at desired correlation angles
        for angle in angles:
            self.ax.plot([angle, angle], [self.srange[0], self.srange[1] * self.ref_std],
                         color='deepskyblue', linestyle='dotted', linewidth=0.8)
        r = self.srange[1] * self.ref_std * 1.05  # radius slightly outside the max grid
        # Manually add labels with correct rotation
        for corr, angle in zip(correlations, angles):
            deg = np.degrees(angle)
            self.ax.text(angle, r, f"{corr:.2f}",
                         ha='left', va='center',
                         rotation=deg if deg <= 180 else deg - 360,
                         rotation_mode='anchor',
                         fontsize=8, fontname='Times New Roman')
        self.ax.set_thetagrids([], labels=[]) # Hide default theta tick labels


        # self.ax.set_title("Taylor Diagram", fontsize=9, font='Times new roman')
        self.ax.set_rlabel_position(270)
        # Set the font you want
        std_font = fm.FontProperties(family='Times New Roman', size=8)
        # Force rendering to ensure tick labels are created
        self.fig.canvas.draw()
        # Apply font only to right-side standard deviation tick labels
        for label in self.ax.get_yticklabels():
            label.set_fontproperties(std_font)

        # Get current radial tick values
        rticks = self.ax.get_yticks()
        
        # Add mirrored radial labels at 180°
        for rtick in rticks:
            if self.srange[0] <= rtick <= self.srange[1] * self.ref_std:
                self.ax.text(np.radians(180), rtick, f"{rtick:.1f}",
                             ha='center', va='top',  # align properly with right side
                             fontsize=8,
                             fontname='Times New Roman')
        
        self.ax.grid(True)
        # Customize the grid lines
        for gridline in self.ax.xaxis.get_gridlines():
            gridline.set_color('deepskyblue')       # Set line color
            gridline.set_linestyle('dotted')          # Dashed lines
            gridline.set_linewidth(0.8)           # Line width

        self.ax.set_ylim(self.srange[0], self.srange[1] * self.ref_std)
        # Sets the limits of the radial axis (standard deviation), scaled relative to the reference.
        self.ax.plot(0, self.ref_std, 'ko', label=label)  # reference point
        # Plots the reference point at angle 0 (correlation = 1.0), radius = ref_std.

        self.sample_points = []
        # Initializes a list to store the plotted sample points.

    def add_sample(self, std, corrcoef, label='', marker='o', color='C0'):
        # This adds a sample (i.e., a model result) to the diagram:
        theta = np.arccos(corrcoef)
        # Converts corrcoef to angle using arccos.
        r = std
        # std is used as radius.
        p = self.ax.plot(theta, r, marker, label=label, color=color)
        self.sample_points.append(p)
        return p

    def add_contours(self, levels=10, **kwargs):
        rs, ts = np.meshgrid(np.linspace(self.srange[0], self.srange[1] * self.ref_std, 100),
                             np.linspace(0, np.pi/1, 100))
        # Creates a 2D meshgrid of radii (rs) and angles (ts) to compute contours over the polar space.
        std = rs
        corr = np.cos(ts)
        rms = np.sqrt(self.ref_std**2 + std**2 - 2 * self.ref_std * std * corr)
        # Uses the law of cosines to calculate centered RMS difference between the reference and model points.

        contours = self.ax.contour(ts, rs, rms, levels=levels, colors='forestgreen', linestyles='dashed', linewidths=0.8, **kwargs)
        return contours
        # Plots RMSE as contour lines over the diagram.
        # Returns the contour object for labeling or styling.
        
    


# Example data
ref_std = 1.0
models = {
    'Model A': (1.1, 0.85),
    'Model B': (0.9, 0.95),
    'Model C': (1.3, 0.7),
    'Model D': (1.0, 0.6),
}

fig = plt.figure(figsize=(6,5))
dia = TaylorDiagram(ref_std, fig=fig, label="Obs")
# label=label: gives it a legend label like "Reference".

colors = plt.cm.tab10.colors
for i, (label, (std, corr)) in enumerate(models.items()):
    dia.add_sample(std, corr, label=label, color=colors[i])

contours = dia.add_contours(levels=10)
# linestyles: https://matplotlib.org/stable/gallery/lines_bars_and_markers/linestyles.html
plt.clabel(contours, inline=1, fontsize=7, fmt="%.2f")

angle = np.deg2rad(15)
legend_font = fm.FontProperties(family='Times New Roman', size=8)
plt.legend(loc='lower left', bbox_to_anchor=(0.5 + np.cos(angle)/2.8, 0.5 + np.sin(angle)/2.5), prop=legend_font)
plt.tight_layout()
plt.show()



# %% Automatic code with axes labels


import matplotlib.pyplot as plt
import numpy as np
import matplotlib.font_manager as fm


class TaylorDiagram:
    def __init__(self, ref_std, fig=None, rect=111, label='Reference', srange=(0, 1.5),
                 theta_range=(0, 90)):  # New: theta_range in degrees
        self.ref_std = ref_std
        self.srange = srange
        self.theta_min, self.theta_max = theta_range

        if fig is None:
            fig = plt.figure(figsize=(9 / 2.54, 6 / 2.54))
        self.fig = fig
        self.ax = fig.add_subplot(rect, polar=True)

        # Configure polar plot
        self.ax.set_theta_direction(1)
        self.ax.set_theta_offset(0)
        self.ax.set_thetamin(self.theta_min)
        self.ax.set_thetamax(self.theta_max)

        # Define correlation range using linear theta spacing
        n_lines = 11
        angles = np.linspace(np.radians(self.theta_min), np.radians(self.theta_max), n_lines)
        correlations = np.cos(angles)

        # Draw correlation grid lines
        for angle in angles:
            self.ax.plot([angle, angle], [self.srange[0], self.srange[1] * self.ref_std],
                         color='deepskyblue', linestyle='dotted', linewidth=0.8)

        # Manually place correlation labels
        label_r = self.srange[1] * self.ref_std * 1.02
        for corr, angle in zip(correlations, angles):
            deg = np.degrees(angle)
            self.ax.text(angle, label_r, f"{corr:.2f}",
                         ha='left', va='center',
                         rotation=deg if deg <= 180 else deg - 360,
                         rotation_mode='anchor',
                         fontsize=8, fontname='Times New Roman')

        self.ax.set_thetagrids([], labels=[])

        # Standard deviation ticks and mirrored labels
        self.ax.set_rlabel_position(self.theta_min)
        std_font = fm.FontProperties(family='Times New Roman', size=8)
        self.fig.canvas.draw()

        for label in self.ax.get_yticklabels():
            label.set_fontproperties(std_font)

        rticks = self.ax.get_yticks()
        for rtick in rticks:
            if self.srange[0] <= rtick <= self.srange[1] * self.ref_std:
                offset = 0.05 * self.ref_std  # nudging outward
                self.ax.text(np.radians(self.theta_max), rtick, f"{rtick:.1f}",
                             ha='left' if self.theta_max < 180 else 'right',
                             va='center', fontsize=8, fontname='Times New Roman')

        # Axis titles
        mid_theta = (self.theta_min + self.theta_max) / 2
        mid_angle_rad = np.radians(mid_theta)

        if self.theta_min == 0 and self.theta_max == 180:
            # Centered title under horizontal axis
            self.ax.text(np.radians(0), -0.12 * self.ref_std, "Standard Deviation",
                         ha='center', va='top', fontsize=9, fontname='Times New Roman', transform=self.ax.transData)
        else:
            # Titles along std dev axes, centered on the lines and parallel to them
            label_r = self.srange[1] * self.ref_std * 0.55
            self.ax.text(np.radians(self.theta_min), label_r, "Standard Deviation",
                         ha='center', va='center', rotation=self.theta_min,
                         rotation_mode='anchor', fontsize=9, fontname='Times New Roman')
            self.ax.text(np.radians(self.theta_max), label_r, "Standard Deviation",
                         ha='center', va='center', rotation=self.theta_max,
                         rotation_mode='anchor', fontsize=9, fontname='Times New Roman')

        # Correlation axis title
        corr_title_r = self.srange[1] * self.ref_std * 1.12
        self.ax.text(mid_angle_rad, corr_title_r, "Correlation",
                     ha='center', va='center', rotation=mid_theta - 90,
                     rotation_mode='anchor', fontsize=9, fontname='Times New Roman')

        # Centered RMSE axis title near left grid
        rmse_label_angle = np.radians(self.theta_max)
        rmse_label_r = self.srange[1] * self.ref_std * 0.8
        self.ax.text(rmse_label_angle, rmse_label_r, "centered \n RMSE",
                     ha='left', va='center', rotation=mid_theta - 7,
                     fontsize=9, fontname='Times New Roman', color='forestgreen')

        # Grid
        self.ax.grid(True)
        for gridline in self.ax.xaxis.get_gridlines():
            gridline.set_color('deepskyblue')
            gridline.set_linestyle('dotted')
            gridline.set_linewidth(0.8)

        self.ax.set_ylim(self.srange[0], self.srange[1] * self.ref_std)
        self.ax.plot(0, self.ref_std, 'ko', label='Obs')  # FIXED: ensure 'Obs' label
        self.sample_points = []

    def add_sample(self, std, corrcoef, label='', marker='o', color='C0'):
        theta = np.arccos(corrcoef)
        p = self.ax.plot(theta, std, marker, label=label, color=color)
        self.sample_points.append(p)
        return p

    def add_contours(self, levels=10, **kwargs):
        rs, ts = np.meshgrid(
            np.linspace(self.srange[0], self.srange[1] * self.ref_std, 100),
            np.linspace(np.radians(self.theta_min), np.radians(self.theta_max), 100)
        )
        std = rs
        corr = np.cos(ts)
        rms = np.sqrt(self.ref_std**2 + std**2 - 2 * self.ref_std * std * corr)

        contours = self.ax.contour(ts, rs, rms,
                                   levels=levels,
                                   colors='forestgreen',
                                   linestyles='dashed',
                                   linewidths=0.8,
                                   **kwargs)
        return contours




# ===========================
# Example usage
# ===========================

ref_std = 1.0
models = {
    'Model A': (1.1, 0.85),
    'Model B': (0.9, 0.95),
    'Model C': (1.3, 0.7),
    'Model D': (1.0, 0.6),
}

fig = plt.figure(figsize=(8.0/2.54, 10/2.54))
dia = TaylorDiagram(ref_std, fig=fig, label="Obs")

colors = plt.cm.tab10.colors
for i, (label, (std, corr)) in enumerate(models.items()):
    dia.add_sample(std, corr, label=label, color=colors[i])

contours = dia.add_contours(levels=10)
labels = plt.clabel(contours, inline=1, fontsize=8, fmt="%.2f")
for txt in labels:
    txt.set_fontname('Times New Roman')

# Custom legend with font
# angle = np.deg2rad(15)
# legend_font = fm.FontProperties(family='Times New Roman', size=8)
# plt.legend(loc='lower left',
#            bbox_to_anchor=(0.5 + np.cos(angle)/2.8,
#                            0.5 + np.sin(angle)/2.5),
#            prop=legend_font)

plt.tight_layout()
plt.show()


# %%

import matplotlib.pyplot as plt
import numpy as np
import matplotlib.font_manager as fm
from scipy.stats import gaussian_kde


class TaylorDiagram:
    def __init__(self, ref_std, fig=None, rect=111, label='Reference',
                 srange=(0, 1.5), theta_range=(0, 60), annot_text=None):  # Theta range in degrees
        self.ref_std = ref_std
        self.srange = srange
        self.theta_min, self.theta_max = theta_range

        if fig is None:
            fig = plt.figure(figsize=(9/2.54, 6/2.54))
        self.fig = fig
        self.ax = fig.add_subplot(rect, polar=True)

        # Configure polar plot
        self.ax.set_theta_direction(1)  # 1: counterclockwise
        self.ax.set_theta_offset(0 * np.pi/3)  # offset for the location of 0 in radians
        self.ax.set_thetamin(self.theta_min)
        self.ax.set_thetamax(self.theta_max)

        # Define correlation range using linear theta spacing
        n_lines = 11  # number of grid lines for correlation, R
        angles = np.linspace(np.radians(self.theta_min), np.radians(self.theta_max), n_lines)
        correlations = np.cos(angles)

        # Draw correlation grid lines
        for angle in angles:
            self.ax.plot([angle, angle], [self.srange[0], self.srange[1] * self.ref_std],
                         color='deepskyblue', linestyle='dotted', linewidth=0.8)

        # Correlation labels
        label_r = self.srange[1] * self.ref_std * 1.02
        for corr, angle in zip(correlations, angles):
            deg = np.degrees(angle)
            self.ax.text(angle, label_r, f"{corr:.2f}",
                         ha='left', va='center',
                         rotation=deg if deg <= 180 else deg - 360,
                         rotation_mode='anchor',
                         fontsize=9, fontname='Times New Roman')

        self.ax.set_thetagrids([], labels=[])

        # Standard deviation ticks and mirrored labels
        self.ax.set_rlabel_position(self.theta_min)
        std_font = fm.FontProperties(family='Times New Roman', size=9)
        self.fig.canvas.draw()

        for label in self.ax.get_yticklabels():
            label.set_fontproperties(std_font)

        rticks = self.ax.get_yticks()
        for rtick in rticks:
            if self.srange[0] <= rtick <= self.srange[1] * self.ref_std:
                offset = 0.00 * self.ref_std  # nudging outward
                self.ax.text(np.radians(self.theta_max), rtick, f"{rtick:.1f}",
                             ha='left' if self.theta_max < 180 else 'right',
                             va='center', fontsize=9, fontname='Times New Roman')

        # Axis titles
        mid_theta = (self.theta_min + self.theta_max) / 2
        mid_angle_rad = np.radians(mid_theta)

        if self.theta_min == 0 and self.theta_max == 180:
            # Centered title under horizontal axis
            self.ax.text(np.radians(0), -0.12 * self.ref_std, "Standard deviation",
                         ha='center', va='top', fontsize=10, fontname='Times New Roman', transform=self.ax.transData)
        else:
            # Titles along std dev axes
            label_r = self.srange[1] * self.ref_std * 0.55
            self.ax.text(np.radians(self.theta_min), label_r, "Standard deviation, $\sigma$ (Normalized)",
                         ha='center', va='top', rotation=self.theta_min, rotation_mode='anchor', fontsize=10,
                         fontname='Times New Roman')
            self.ax.text(np.radians(self.theta_max), label_r, "Standard deviation, $\sigma$ (Normalized)",
                         ha='center', va='center', rotation=self.theta_max, rotation_mode='anchor', fontsize=10,
                         fontname='Times New Roman')

        # Correlation axis title
        corr_title_r = self.srange[1] * self.ref_std * 1.12
        self.ax.text(mid_angle_rad, corr_title_r, "Correlation, R",
                     ha='center', va='center', rotation=mid_theta - 90,
                     rotation_mode='anchor', fontsize=10, fontname='Times New Roman')

        # Centered RMSE axis title near left grid
        rmse_label_angle = np.radians(self.theta_max)
        rmse_label_r = self.srange[1] * self.ref_std * 0.7
        self.ax.text(rmse_label_angle, rmse_label_r, "RMSE$_c$",
                     ha='left', va='center', rotation=mid_theta - 7,
                     fontsize=9, fontname='Times New Roman', color='forestgreen')

        # Grid
        self.ax.grid(True)
        for gridline in self.ax.xaxis.get_gridlines():
            gridline.set_color('deepskyblue')
            gridline.set_linestyle('dotted')
            gridline.set_linewidth(0.8)

        self.ax.set_ylim(self.srange[0], self.srange[1] * self.ref_std)
        self.ax.plot(0, self.ref_std, 'ko', label='Obs')
        self.sample_points = []

        # Annotations (if provided)
        if annot_text is not None:
            text_angle = np.radians(self.theta_max / 2)
            text_r = self.srange[1] / 2
            self.ax.text(text_angle, text_r, annot_text,
                         ha='left', va='center', rotation=mid_theta * 0,
                         fontsize=9, fontname='Times New Roman', color='black',
                         bbox=dict(facecolor='white', edgecolor='black', boxstyle='round', linewidth=0.5))

    def add_sample(self, std, corrcoef, label='', number_marker=None,
                   color='C0'):
        theta = np.arccos(np.clip(corrcoef, -1, 1))
        p = self.ax.plot(theta, std, 'o', markersize=0, color=color)
        # Add text as numeric marker
        if number_marker is not None:
            self.ax.text(theta, std, str(number_marker),
                         ha='center', va='center', rotation=self.theta_min - 120,
                         fontsize=10, color=color, fontweight='bold')
        self.sample_points.append(p)
        return p

    def add_contours(self, levels=10, **kwargs):
        rs, ts = np.meshgrid(np.linspace(self.srange[0], self.srange[1] * self.ref_std, 100),
                             np.linspace(np.radians(self.theta_min), np.radians(self.theta_max), 100))
        std = rs
        corr = np.cos(ts)
        rms = np.sqrt(self.ref_std**2 + std**2 - 2 * self.ref_std * std * corr)

        contours = self.ax.contour(ts, rs, rms,
                                   levels=levels,
                                   colors='forestgreen',
                                   linestyles='dashed',
                                   linewidths=0.8,
                                   **kwargs)
        return contours

    # KDE-based uncertainty contours
    def add_distribution_kde(self, std_array, corr_array, n_levels=4, color='gray', alpha=0.5):
        # Clean and clip data
        mask = np.isfinite(std_array) & np.isfinite(corr_array)
        std_array = std_array[mask]
        corr_array = np.clip(corr_array[mask], -1, 1)

        if len(std_array) == 0 or len(corr_array) == 0:
            print("Warning: No valid data for KDE contours.")
            return

        # Convert to polar coordinates
        theta = np.arccos(corr_array)
        r = std_array
        values = np.vstack([theta, r])
        kde = gaussian_kde(values)

        # Common grid
        theta_grid = np.linspace(np.radians(self.theta_min), np.radians(self.theta_max), 100)
        r_grid = np.linspace(self.srange[0], self.srange[1] * self.ref_std, 100)
        Theta, R = np.meshgrid(theta_grid, r_grid)

        coords = np.vstack([Theta.ravel(), R.ravel()])
        density = kde(coords).reshape(Theta.shape)

        # Normalize density
        density /= density.max()
        levels = np.linspace(0.3, 0.9, n_levels)

        self.ax.contour(Theta, R, density, levels=levels, colors=color, alpha=alpha)

    def add_sample_distribution(self, std_mean, corr_mean, std_array, corr_array,
                                label='', number_marker=None, color='C0', alpha=0.3, n_levels=4):
        # Plot numeric marker
        self.add_sample(std_mean, corr_mean, label=label,
                        number_marker=number_marker, color=color)
        # Add KDE contours
        self.add_distribution_kde(std_array, corr_array,
                                  n_levels=n_levels, color=color, alpha=alpha)


# ============================
# Example Usage with 4 Points
# ============================
if __name__ == "__main__":
    ref_std = 1.0
    models = {
        'Model 1': (1.1, 0.85),
        'Model 2': (0.9, 0.95),
        'Model 3': (1.3, 0.7),
        'Model 4': (1.05, 0.8),
    }

    # Simulate bootstrap data for uncertainty zones
    boot_data = {
        name: (np.random.normal(std, 0.05, 200), np.random.normal(corr, 0.03, 200))
        for name, (std, corr) in models.items()
    }

    fig = plt.figure(figsize=(6, 5))
    dia = TaylorDiagram(ref_std, fig=fig, label="Obs")

    colors = plt.cm.tab10.colors  # 10 distinct colors

    for i, (label, (std_mean, corr_mean)) in enumerate(models.items()):
        boot_std, boot_corr = boot_data[label]
        dia.add_sample_distribution(std_mean, corr_mean, boot_std, boot_corr,
                                    label=label, number_marker=i+1,
                                    color=colors[i], alpha=0.4, n_levels=5)

    contours = dia.add_contours(levels=10)
    plt.clabel(contours, inline=1, fontsize=7, fmt="%.2f")

    legend_font = fm.FontProperties(family='Times New Roman', size=8)
    plt.legend(prop=legend_font)
    plt.tight_layout()
    plt.show()

