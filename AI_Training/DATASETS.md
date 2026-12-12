# Datasets

The full datasets are not in this repository. They are clinical photos owned by other groups, so request them from the source. A few sample images do appear: in saved notebook outputs, in the paper and poster, as test inputs in `backend/`, and as demo reports in the app (Peradeniya images C-4-7-4, C-9-7-2 and C-10-6-2). Expected location: `AI_Training/datasets/`, which is ignored by git.

| Dataset | Local folder | Local contents | Source and terms |
|---|---|---|---|
| Oral cavity images, University of Peradeniya | `Raw Data/` | 3,000 images, 714 patients, COCO annotations, image and patient CSVs | Piyarathne et al. 2024, [doi:10.1016/j.oraloncology.2024.106946](https://doi.org/10.1016/j.oraloncology.2024.106946) |
| AutoOral | `Autooral_dataset/` | 420 image and mask pairs (377 train, 15 validation, 28 test) | Jiang et al. 2024, [doi:10.1038/s41598-024-69125-9](https://doi.org/10.1038/s41598-024-69125-9), [code and data](https://github.com/wurenkai/HF-UNet-and-Autooral-dataset). Cite the paper if you use it. |
| Throat Cancer v1 (Roboflow) | `Raw Data/DetectionDatasetRaw/` | COCO export dated 2024-12-30; its README lists 3,009 images | [Roboflow Universe](https://universe.roboflow.com/imtiaz-dnbf3/throat-cancer-l6af2), CC BY 4.0 |

The paper also uses two Kaggle datasets, "ORAL CANCER DATASET" and "Oral Lesions: Malignancy Detection Dataset".

## Derived sets

| Folder | Contents | Built by |
|---|---|---|
| `classification_dataset/` | 2,183 cancer and 2,488 no-cancer lesion crops, including augmented copies | `Classification_Model_Data_Processing.ipynb` |
| `detection_dataset/` | YOLO-style images and labels: 2,480 train, 698 validation | `roboflow_pipeline.py` |
| `detection_datasetv2/` | Same format: 1,819 train, 452 validation | Not recorded in the scripts |

In `classification_dataset/`, the "cancer" class combines OPMD and oral cancer.

Aggregate counts are in [`results/dataset_summary.csv`](../results/dataset_summary.csv).
