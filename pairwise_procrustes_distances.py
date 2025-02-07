import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.spatial.distance import pdist
from scipy.stats import t

def scaling(x, y, z):
    """
    Scale landmarks to centroid size.
    """
    num_point = x.shape[1]
    C = np.mean(np.stack((x, y, z), axis=-1), axis=1)
    CS = np.sqrt(np.sum((x - C[:, None, 0])**2 + (y - C[:, None, 1])**2 + (z - C[:, None, 2])**2, axis=1))
    return (x - C[:, None, 0]) / CS[:, None], (y - C[:, None, 1]) / CS[:, None], (z - C[:, None, 2]) / CS[:, None]

def rotation(pc_x, pc_y, pc_z):
    """
    Rotate landmarks to a common orientation.
    """
    num_point = pc_x.shape[1]
    num_samples = pc_x.shape[0]
    a = np.radians(np.arange(-5, 6, 1))

    rotated_x = np.zeros((num_samples, num_point, len(a), len(a), len(a)))
    rotated_y = np.zeros_like(rotated_x)
    rotated_z = np.zeros_like(rotated_x)

    for i, a1 in enumerate(a):
        R1 = np.array([[np.cos(a1), -np.sin(a1), 0], [np.sin(a1), np.cos(a1), 0], [0, 0, 1]])
        for j, a2 in enumerate(a):
            R2 = np.array([[np.cos(a2), 0, np.sin(a2)], [0, 1, 0], [-np.sin(a2), 0, np.cos(a2)]])
            for k, a3 in enumerate(a):
                R3 = np.array([[1, 0, 0], [0, np.cos(a3), -np.sin(a3)], [0, np.sin(a3), np.cos(a3)]])
                for p in range(num_samples):
                    pcr = R1 @ R2 @ R3 @ np.vstack((pc_x[p], pc_y[p], pc_z[p]))
                    rotated_x[p, :, i, j, k] = pcr[0, :]
                    rotated_y[p, :, i, j, k] = pcr[1, :]
                    rotated_z[p, :, i, j, k] = pcr[2, :]

    return rotated_x, rotated_y, rotated_z

# Define directories (generic paths for public use)
dir1 = "./data/movil_landmarks/"
dir2 = "./data/fotogrametria_landmarks/"
numLandmarks = 21

# Get landmark files
files = [f for f in os.listdir(dir1) if f.endswith(".txt")]

# Initialize variables
X1, Y1, Z1 = np.zeros((len(files), numLandmarks)), np.zeros((len(files), numLandmarks)), np.zeros((len(files), numLandmarks))
X2, Y2, Z2 = np.zeros_like(X1), np.zeros_like(Y1), np.zeros_like(Z1)

# Process each file
for i, file_name in enumerate(files):
    print(f"Processing file: {file_name}")
    data1 = np.loadtxt(os.path.join(dir1, file_name))[:, :3]
    data2 = np.loadtxt(os.path.join(dir2, file_name))[:, :3]
    X1[i, :], Y1[i, :], Z1[i, :] = data1.T
    X2[i, :], Y2[i, :], Z2[i, :] = data2.T

# Apply scaling and rotation
pc1_x, pc1_y, pc1_z = scaling(X1, Y1, Z1)
pc2_x, pc2_y, pc2_z = scaling(X2, Y2, Z2)
pc1_x_r, pc1_y_r, pc1_z_r = rotation(pc1_x, pc1_y, pc1_z)
pc2_x_r, pc2_y_r, pc2_z_r = rotation(pc2_x, pc2_y, pc2_z)

# Compute distances
distances1 = pdist(np.column_stack((pc1_x_r.flatten(), pc1_y_r.flatten(), pc1_z_r.flatten())), 'euclidean')
distances2 = pdist(np.column_stack((pc2_x_r.flatten(), pc2_y_r.flatten(), pc2_z_r.flatten())), 'euclidean')

# Compute correlation
coef_corr = np.corrcoef(distances1, distances2)[0, 1]
p = np.polyfit(distances1, distances2, 1)
y_fit = np.polyval(p, distances1)

# Compute p-value
N = len(files)
T_statistic = (coef_corr * np.sqrt(N - 2)) / np.sqrt(1 - coef_corr**2)
d_freedom = N - 2
p_value = 1 - t.cdf(T_statistic, d_freedom)
print(f"p-value: {p_value}")

# Scatter plot with regression line
plt.figure()
plt.scatter(distances1, distances2, c='blue', alpha=0.7, label="Data")
plt.plot(distances1, y_fit, '-r', linewidth=2, label="Regression Line")
plt.xlabel("MP LM centroid size")
plt.ylabel("PGM LM centroid size")
plt.title(f"Correlation Coefficient: {coef_corr:.4f}")
plt.legend()
plt.grid(True)
plt.show()
