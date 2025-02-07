import open3d as o3d
import numpy as np
import os
import pandas as pd
import matplotlib.pyplot as plt

def compute_surface_distances(high_quality_mesh, low_cost_mesh):
    """
    Compute point-to-point surface distances between two 3D meshes.

    Parameters:
        high_quality_mesh (str): Path to the high-quality reference mesh.
        low_cost_mesh (str): Path to the low-cost test mesh.

    Returns:
        numpy.ndarray: Array of computed distances.
    """
    # Load meshes
    ref_mesh = o3d.io.read_triangle_mesh(high_quality_mesh)
    test_mesh = o3d.io.read_triangle_mesh(low_cost_mesh)

    # Convert meshes to point clouds
    ref_points = np.asarray(ref_mesh.vertices)
    test_points = np.asarray(test_mesh.vertices)

    # Create a KD-Tree for the reference mesh
    ref_point_cloud = o3d.geometry.PointCloud()
    ref_point_cloud.points = o3d.utility.Vector3dVector(ref_points)
    ref_tree = o3d.geometry.KDTreeFlann(ref_point_cloud)

    # Compute nearest neighbor distances
    distances = []
    for point in test_points:
        [_, idx, _] = ref_tree.search_knn_vector_3d(point, 1)
        nearest_point = ref_points[idx[0]]
        distances.append(np.linalg.norm(point - nearest_point))

    return np.array(distances)

# Define input directories (generic paths for public use)
high_quality_dir = "./data/high_quality_meshes/"
methods_directories = {
    "3DDFA_v3": "./data/3DDFA_v3/",
    "Era3D": "./data/Era3D/",
    "HRN": "./data/HRN/",
    "Movil": "./data/Movil/"
}

# Store results
results = []

# Process each high-quality mesh
for high_quality_file in os.listdir(high_quality_dir):
    if high_quality_file.endswith(".ply"):
        high_quality_path = os.path.join(high_quality_dir, high_quality_file)
        identifier = high_quality_file.split(".")[0]  # Extract ID (e.g., "001")

        print(f"Processing {high_quality_file}...")

        # Compare with each low-cost method
        for method, directory in methods_directories.items():
            low_cost_path = os.path.join(directory, f"{identifier}.ply")
            if os.path.exists(low_cost_path):
                print(f"  Comparing with {low_cost_path} in {method}...")

                # Compute distances
                distances = compute_surface_distances(high_quality_path, low_cost_path)

                # Store results
                results.append({
                    "HighQuality": high_quality_file,
                    "Method": method,
                    "Avg Distance (mm)": np.mean(distances),
                    "Max Distance (mm)": np.max(distances),
                    "Std Deviation": np.std(distances),
                    "Distances": distances.tolist()
                })
            else:
                print(f"  File {identifier}.ply not found in {method}")

# Create a DataFrame with results
df = pd.DataFrame(results)
df.to_csv("./results/comparison_results.csv", index=False)
print("Results saved to ./results/comparison_results.csv")

# Generate histograms for each method and high-quality mesh
for result in results:
    high_quality_file = result["HighQuality"]
    method = result["Method"]
    distances = result.get("Distances", [])

    if distances:
        plt.figure()
        plt.hist(distances, bins=50, alpha=0.7, label=method)
        plt.xlabel("Surface Distance (mm)")
        plt.ylabel("Frequency")
        plt.title(f"Distance Distribution - {high_quality_file} vs {method}")
        plt.legend()
        plt.show()
