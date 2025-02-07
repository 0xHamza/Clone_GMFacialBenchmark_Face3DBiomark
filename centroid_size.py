import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import t

def compute_centroid_size(landmarks):
    """
    Compute the centroid size of a given set of 3D landmarks.

    Parameters:
        landmarks (numpy.ndarray): Array of shape (N,3) containing the 3D coordinates.

    Returns:
        float: Computed centroid size.
    """
    centroid = np.mean(landmarks, axis=0)
    centroid_size = np.sum(np.sqrt(np.sum((landmarks - centroid) ** 2, axis=1)))
    return centroid_size

# Define input directories (generic paths for public use)
dir1 = "./data/movil_landmarks/"
dir2 = "./data/fotogrametria_landmarks/"

# Get list of landmark files
files = [f for f in os.listdir(dir1) if f.endswith(".txt")]

centroid_size_all = []

for file_name in files:
    print(f"Processing file: {file_name}")

    # Load landmark data
    data1 = np.loadtxt(os.path.join(dir1, file_name))[:, :3]  # Extract XYZ columns
    data2 = np.loadtxt(os.path.join(dir2, file_name))[:, :3]

    # Compute centroid sizes
    centroid_size1 = compute_centroid_size(data1)
    centroid_size2 = compute_centroid_size(data2)

    centroid_size_all.append([centroid_size1, centroid_size2])

# Convert results to a NumPy array
centroid_size_all = np.array(centroid_size_all)

# Extract values for correlation analysis
x = centroid_size_all[:, 0]
y = centroid_size_all[:, 1]

# Compute correlation coefficient
coef_corr = np.corrcoef(x, y)[0, 1]

# Linear regression
p = np.polyfit(x, y, 1)
y_fit = np.polyval(p, x)

# Compute p-value
N = len(files)
T_statistic = (coef_corr * np.sqrt(N - 2)) / (np.sqrt(1 - coef_corr**2))
d_freedom = N - 2
p_value = 1 - t.cdf(T_statistic, d_freedom)

print(f"p-value: {p_value}")

# Scatter plot with regression line
plt.figure()
plt.scatter(x, y, c='blue', label="Data", alpha=0.7)
plt.plot(x, y_fit, '-r', linewidth=2, label="Regression Line")
plt.xlabel("MP LM centroid size")
plt.ylabel("PGM LM centroid size")
plt.title(f"Correlation Coefficient: {coef_corr:.4f}")
plt.legend()
plt.grid(True)
plt.show()
