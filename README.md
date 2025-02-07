# Geometric Morphometrics Benchmark for the Evaluation of Low-Cost 3D Facial Models
```

```

<img src="Images/FiguraIntro.png" alt="Overview" width="50"/>

---

## Updates

- 07-02-2025 : Initial commit

---

## Requriements

The evaluation code has been tested in Windows 10 without a GPU. It has been tested with the following Python dependencies:

- python==3.10
- pymeshlab
- numpy
- open3d
- pandas
- scipy
- matplotlib

---


## Benchmark

### Face acquistion and reconstruction

This benchmark is designed for the comparison of 3D facial models. In the paper, high-quality reconstructions obtained via stereophotogrammetry were compared against low-cost reconstructions using structured light from mobile phones and 3D reconstruction methods from 2D images, such as [HRN](https://github.com/youngLBW/HRN), [3DDFA_V3](https://github.com/wang-zidu/3DDFA-V3), and [Era3D](https://github.com/pengHTYX/Era3D).

Once the 3D facial models are acquired or reconstructed, it is crucial to orient, scale, and align all models. Tools like [MeshLab](https://www.meshlab.net/) or [CloudCompare](https://www.danielgm.net/cc/) can be used for this purpose. As a reference for scale and orientation, you can use the landmarks available in the `Data` folder.

<img src="Images/AlignmentML.png" alt="Overview" width="50"/>

After aligning all 3D facial models, you can use the following script to extract cropped 3D facial models based on a sphere with a radius of **r = 100mm**, centered at the nose tip.

```bash
>> python face_extraction.py
```

### 3D landmarking

Automatic registration of 3D anatomical facial coordinates is performed using the [MVCNN](https://github.com/RasmusRPaulsen/Deep-MVLM) method. The trained model, which is designed to detect 21 landmarks using 25 views and the depth channel, can be download from this [link]().

<img src="Images/LandmarkDefinition.png" alt="Overview" width="50"/>

Note: It is essential that the models are properly scaled and oriented for the method to function correctly. The path to the model must be included in the `config.json` file.

### Geometry evaluation

The geometric evaluation of the benchmark is based on two metrics, the point-to-point distance and the surface deviation between the 3D meshes.

For the calculation of the point-to-point distances, we can use the following script adapting the paths of the folders.

```bash
>> python point_point_distances.py
```

For the analysis of the surface deviation, we can use tools such as [MeshLab](https://www.meshlab.net/) or [CloudCompare](https://www.danielgm.net/cc/)

<img src="Images/SurfaceDeviation.png" alt="Overview" width="50"/>

### Geometric Morphometrics evaluation

For the evaluation based on GM, the 3D coordinates of the anatomical landmarks were used. This evaluation was based on the calculation of two morphometric variables --Centroid Size (CS) and Pairwise Procrustes Distances (PPD)- accompanied by a GPA and EDMA analysis for the global and local characterisation of facial morphology.

For Centroid Size (CS) computation from the `.txt` landmarks files:

```bash
>> python centroid_size.py
```

For Pairwise Procrustes Distances (PPD) computation from the `.txt` landmarks files:

```bash
>> python pairwise_procrustes_distances.py
```

FALTA GPA Y EDMA!!!


---

## Acknowledgements
We are grateful for the voluntary collaboration of all participants. We also acknowledge EuroHPC JU for awarding the project ID EHPC-043 access to MareNostrum5 at BSC. This research was supported by AGAUR's Knowledge Industry Programme (2021 LLAV 00044), the Joan Oró grant from the DRU of the Generalitat de Catalunya (2024 FI-3 00160) and the European Social Fund, and by the Fundación Álvaro Entrecanales-Lejeune predoctoral grant.

## Credits
This project uses [MVCNN](https://github.com/RasmusRPaulsen/Deep-MVLM) landamrking model of [Ramus R. Paulsen](https://people.compute.dtu.dk/rapa/) and 3D facial models reconstruction methods  [HRN](https://github.com/youngLBW/HRN), [3DDFA_V3](https://github.com/wang-zidu/3DDFA-V3), and [Era3D](https://github.com/pengHTYX/Era3D).
