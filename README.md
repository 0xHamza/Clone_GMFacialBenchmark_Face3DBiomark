# A Geometric and Morphometric Methodology for Evaluating Low-Cost 3D Facial Acquisition and Reconstruction Techniques
Álvaro Heredia-Lidón, Alejandro Moñux-Bernal, Alejandro González, Luis M. Echeverry-Quiceno, Mireia Andreu-Montoriol, Susanna Gallardo, Aroa Casado, María Esther Esteban, Neus Martínez-Abadías and Xavier Sevillano.
```

```

<img src="Images/FiguraIntro.png" alt="Overview" width="50"/>

---

## Updates

- 07-02-2025 : Initial commit

---

## Requriements

The evaluation code has been tested in Windows 10 without a GPU. It has been tested with the following with Matlab and Python dependencies:

- python==3.10
- pymeshlab
- numpy
- open3d
- pandas
- scipy
- matplotlib
- scikit-learn

For the geometrical evaluation, a 3D processing software like [MeshLab](https://www.meshlab.net/) or [CloudCompare](https://www.danielgm.net/cc/) is needed.

---


## Methodology

### Face acquistion and reconstruction

We propose a new evaluation methodology for low-cost 3D facial acquisition and reconstruction methods, which extends beyond traditional geometric assessments by incorporating GM-based metrics. To test our methodology, we compared smartphone-based 3D scans captured with [Face3DBiomark](https://zenodo.org/records/14843587) with 2D image-based deep learning 3D reconstruction methods such as [HRN](https://github.com/youngLBW/HRN), [3DDFA_V3](https://github.com/wang-zidu/3DDFA-V3), and [Era3D](https://github.com/pengHTYX/Era3D), using high-resolution stereophotogrammetry models as ground truth.  

The first step of the methodology is to acquire/reconstruct the 3D facial models. Each method reconstructs 3D facial models with a different number of vertices, size and orientation, therefore, a data normalisation process is necessary.

To this end, tools like [MeshLab](https://www.meshlab.net/) or [CloudCompare](https://www.danielgm.net/cc/) can be used. As a reference for scale and orientation, you can use the landmarks available in the `Data` folder or landmarks registered on your high cost reference.

<img src="Images/AlignmentML.png" alt="Overview" width="50"/>

After aligning all 3D facial models, you can use the following script to extract cropped 3D facial models based on a sphere with a radius of **r = 100mm**, centered at the nose tip.

```bash
>> python face_extraction.py
```

### 3D landmarking

The next step in the methodology is to code facial morphology by recording anatomical landmarks. To do this, we use the [MVCNN](https://github.com/RasmusRPaulsen/Deep-MVLM) method. The trained model, which is designed to detect 21 landmarks using 25 views and the depth channel, can be download from this [link](https://drive.google.com/drive/folders/1X762pV9GY4Ate-P4wQOx4wq2D3XTmLOq?usp=drive_link).

<img src="Images/LandmarkDefinition.png" alt="Overview" width="50"/>

Note: It is essential that the models are properly scaled and oriented for the method to function correctly. The path to the model must be included in the `config.json` file.

### Geometric evaluation

The geometric evaluation of the benchmark is based on two metrics, the point-to-point distance and the surface deviation between the 3D meshes.

For this calculation we can use the built-in functions of [MeshLab](https://www.meshlab.net/) or [CloudCompare](https://www.danielgm.net/cc/) as C2C (cloud-to-cloud) or C2M (cloud-to-mesh) via the GUI or the API/Library.

<img src="Images/SurfaceDeviation.png" alt="Overview" width="50"/>

### Morphometric evaluation

For the evaluation based on GM, the 3D coordinates of the anatomical landmarks were used. This evaluation was based on the calculation of two morphometric variables --Centroid Size (CS) and Pairwise Procrustes Distances (PPD)- accompanied by a GPA and EDMA analysis for the global and local characterisation of facial morphology.

For Centroid Size (CS) computation from the `.txt` landmarks files:

```bash
>> python centroid_size.py
```

For Pairwise Procrustes Distances (PPD) computation from the `.txt` landmarks files:

```bash
>> python pairwise_procrustes_distances.py
```

For the calculation of the GPA and EDMA metrics, it is necessary to sort all the files in an Excel file with a header for each method, where each row corresponds to an individual, with the first column being the name of the individual, and the rest of the columns being X Y Z coordinates separated from the landmarks.

For GPA metrics, run this Matlab script:

```bash
>> gpa.m
```

For EDMA metrics, run this Matlab script:

```bash
>> edma.m
```
---

## Acknowledgements
We are grateful for the voluntary collaboration of all participants. This research was supported by AGAUR's Knowledge Industry Programme (2021 LLAV 00044), the Joan Oró grant from the DRU of the Generalitat de Catalunya (2024 FI-3 00160) and the European Social Fund, by the Fundación Álvaro Entrecanales-Lejeune predoctoral grant and by the Agencia Española de Investigación (PID2020-113609RB-C21/AEI/10.13039/501100011033, PID2023-147001OB-C22). We also acknowledge EuroHPC JU for awarding the project ID EHPC-043 access to MareNostrum5 at Barcelona Supercomputing Center and the Agència de Gestió d’Ajuts Universitaris i de Recerca (AGAUR) of the Generalitat de Catalunya (2021 SGR01396, 2021 SGR00706).

## Credits
This project uses [MVCNN](https://github.com/RasmusRPaulsen/Deep-MVLM) landamrking model of [Ramus R. Paulsen](https://people.compute.dtu.dk/rapa/) and 3D facial models reconstruction methods  [HRN](https://github.com/youngLBW/HRN), [3DDFA_V3](https://github.com/wang-zidu/3DDFA-V3), and [Era3D](https://github.com/pengHTYX/Era3D).
