import os
import pymeshlab as ml
import numpy as np
import open3d as o3d

def read_reference_landmarks(reference_landmarks_file):
    """
    Reads a reference landmarks file and selects specific landmark points.
    
    Parameters:
        reference_landmarks_file (str): Path to the landmarks file
    
    Returns:
        numpy.ndarray: Selected landmark points (Nx3)
    """
    points1 = np.loadtxt(reference_landmarks_file)
    # Select specific landmark indices
    matchedPoints1 = points1[[20, 28, 45, 46, 52], :]
    return matchedPoints1

def process_mesh(mesh_path, landmarks_path):
    """
    Processes a 3D mesh by extracting a face region and saving the modified model.
    
    Parameters:
        mesh_path (str): Path to the input mesh file
        landmarks_path (str): Path to the landmarks file
    """
    # Load mesh
    ms = ml.MeshSet()
    ms.load_new_mesh(mesh_path)

    # Load landmarks
    msl = ml.MeshSet()
    msl.load_new_mesh(landmarks_path, separator=2)

    # Extract face region based on a sphere centered at the nose tip
    nose_tip = msl.current_mesh().vertex_matrix()[2, :]
    radius = 100  # Can be adjusted based on nose size
    ms.compute_selection_by_condition_per_vertex(
        condselect=f"(x-{nose_tip[0]})^2 + (y-{nose_tip[1]})^2 + (z-{nose_tip[2]})^2 <= {radius**2}"
    )
    ms.apply_selection_inverse(invverts=True)
    ms.meshing_remove_selected_vertices()

    # Remove small connected components
    ms.meshing_remove_connected_component_by_diameter(mincomponentdiag=ml.Percentage(50))

    # Save processed mesh
    output_folder = "./processed_meshes/"  # Generic output directory
    os.makedirs(output_folder, exist_ok=True)
    
    filename, ext = os.path.splitext(os.path.basename(mesh_path))
    transformed_mesh_path = os.path.join(output_folder, filename + ext)
    
    ms.save_current_mesh(transformed_mesh_path, binary=False, save_wedge_texcoord=False, save_wedge_color=False, save_face_color=False)
    print(f"Processed mesh saved at: {transformed_mesh_path}")

# Input folders (generic paths)
input_ply_folder = "./input_ply/"
input_landmarks_folder = "./input_landmarks/"

# Process all PLY files in the directory
for filename in os.listdir(input_ply_folder):
    if filename.endswith("64.ply"):
        mesh_path = os.path.join(input_ply_folder, filename)
        landmarks_path = os.path.join(input_landmarks_folder, filename.replace(".ply", "_landmarks.txt"))

        if os.path.exists(landmarks_path):
            print(f"Processing: {mesh_path}")
            process_mesh(mesh_path, landmarks_path)
        else:
            print(f"Landmark file not found for: {mesh_path}")
