# OralScan

**OralScan: Utilizing a Novel Multi-Stage Multi-Modal Architecture for Early Diagnosis of Oral Cancer and Oral Potentially Malignant Disorders**

*Veera Sai Joshik Unnam — Bentonville West High School*
*Advisor: Dr. Michael Gashler — University of Arkansas*

---

## Documents

| Document | File |
|---|---|
| Research Paper (Preprint) | [`Research Paper Preprint.pdf`](./Research%20Paper%20Preprint.pdf) |
| ISEF Poster | [`poster.pdf`](./poster.pdf) |
| Results, figures and training logs | [`results/`](./results) |
| Graphs | [`graphs/`](./graphs) |
| Model architecture and weight status | [`weights/`](./weights) |
| Training code and datasets | [`AI_Training/`](./AI_Training) |
| Mobile app | [`Frontend/`](./Frontend) |
| Media coverage and awards | [`media_coverage/`](./media_coverage) |

---

## Recognition

- **Regeneron ISEF 2025:** Third Award, Translational Medical Science ([awards list](https://www.societyforscience.org/press-release/regeneron-isef-2025-full-awards/)), with Ronak Pai
- **Samsung Solve for Tomorrow 2024-2025:** National Winner and Employee Choice Winner for Bentonville West High School ([announcement](https://news.samsung.com/us/gen-z-alpha-innovators-take-center-stage-samsung-awards-300k-national-winners-15th-annual-solve-for-tomorrow-stem-competition/)), with Ronak Pai and LalitAditya Kameshwaran
- **Congressional Record:** recognized by Sen. John Boozman, May 22, 2025 ([statement](https://www.govinfo.gov/content/pkg/CREC-2025-05-22/html/CREC-2025-05-22-pt1-PgS3111-4.htm))

Press, video and official links are in [`media_coverage/`](./media_coverage).

---

## Overview

Oral cancer affects over **350,000 people annually** with a **53% mortality rate**. Early detection raises a patient's survival rate by more than 60%, yet fewer than 30% of cases are caught at an early stage. Existing methods — biopsies (accurate but expensive and invasive) and intra-oral visual inspections (affordable but inaccurate) — both fall short.

OralScan addresses this gap with a **5-stage, multi-modal computer vision pipeline** that takes an intraoral photograph and self-reported patient risk factors as input and returns a diagnosis of benign, OPMD (oral potentially malignant disorder), or cancerous, along with cancer stage if applicable. The entire pipeline is served through a **cross-platform mobile application** backed by a cloud server, so no specialized hardware is required.

---

## Key Results

| Stage | Metric | Score |
|---|---|---|
| ROI (oral cavity) segmentation | F1 | **98%** |
| Lesion segmentation | F1 | **82%** |
| Cancer classification — image only | F1 | 74% |
| Cancer classification — multi-modal | F1 | **82%** (+11% over single-modal) |
| Cancer stage classification | Precision | **83%** / AUC 0.88 |

These are the scores reported in the paper. See [`results/`](./results) for figures, logs, recomputed metrics and caveats.

### What runs today

The repository contains the app, a server that runs oral cavity (ROI) segmentation, and the segmentation training code. It does not contain trained weights or code for the classification and stage models. In the app, the confidence value and lesion counts for new scans are placeholders. OralScan is a research prototype, not a medical device.

---

## Architecture

The pipeline is split into five sequential stages:

```
Intraoral Image + Risk Factors
        │
        ▼
┌──────────────────────────────────────────────────────────────────┐
│  Stage 1 — ROI Segmentation (Vanilla U-Net, 5-layer)             │
│  Isolates the oral cavity from background noise                  │
└──────────────────────┬───────────────────────────────────────────┘
                       │ Segmented oral cavity
                       ▼
┌──────────────────────────────────────────────────────────────────┐
│  Stage 2 — Lesion Segmentation (ResNet34 backbone U-Net)         │
│  Detects and segments suspicious lesions within the oral cavity  │
└──────────────────────┬───────────────────────────────────────────┘
                       │ Cropped lesion image(s)
           ┌───────────┴────────────┐
           ▼                        ▼
┌─────────────────────┐  ┌──────────────────────────────┐
│  Stage 3 — Image    │  │  Stage 4 — Metadata Encoder  │
│  Encoder            │  │  (XGBoost → FC layer)         │
│  (InceptionV3,      │  │  Inputs: age, sex, alcohol,  │
│   fine-tuned)       │  │  smoking, betel quid          │
└────────┬────────────┘  └──────────────┬───────────────┘
         │ Image feature vector          │ Metadata feature vector
         └────────────┬──────────────────┘
                      │ Concatenation
                      ▼
┌──────────────────────────────────────────────────────────────────┐
│  Stage 5 — Multi-Modal Classifier                                │
│  4-layer FC (GeLU) → Malignant / Benign                          │
└──────────────────────┬───────────────────────────────────────────┘
                       │ if Malignant
                       ▼
┌──────────────────────────────────────────────────────────────────┐
│  Stage 6 — Cancer Stage Classifier (InceptionV4)                 │
│  Early stage / OPMD  vs  Late stage                              │
└──────────────────────────────────────────────────────────────────┘
```

### Stage 1 — ROI Segmentation

| Parameter | Value |
|---|---|
| Architecture | Vanilla U-Net (5-layer depth) |
| Epochs | 25 |
| Activation | Sigmoid |
| Learning Rate | 0.0001 |
| Batch Size | 32 |
| Backbone | None |

A standard U-Net is sufficient for the relatively straightforward task of separating the oral cavity from the image background. The Dice coefficient is used as the primary loss function (F1 = 98%).

### Stage 2 — Lesion Segmentation

| Parameter | Value |
|---|---|
| Architecture | U-Net with ResNet34 backbone |
| Epochs | 25 |
| Activation | Sigmoid |
| Learning Rate | 0.0002 |
| Batch Size | 64 |
| Backbone | ResNet34 (outperformed VGG16, InceptionNetV3, MobileNetV4 by ~20%) |

Lesion patterns are too complex for a vanilla U-Net. Transfer learning via the ResNet34 backbone resolves the overfitting observed when raw intraoral images were used as input; routing ROI-segmented images instead reduces the error rate by 0.14 and achieves F1 = 82%.

### Stage 3 — Image Feature Encoder

InceptionV3 pre-trained on ImageNet is fine-tuned on the classification dataset as a binary classifier. Once training is complete, the final classification head is removed, exposing a feature vector that represents the visual characteristics of the lesion.

### Stage 4 — Metadata Feature Encoder

Patient risk factors are one-hot encoded and passed through:
1. **XGBoost** — captures non-linear relationships between risk factors
2. **Fully Connected Layer** — compresses to a fixed-size feature vector

Risk factor schema:

| Factor | Type | Range |
|---|---|---|
| Age | Integer | 18–100 years |
| Gender | Boolean | Male / Female |
| Alcohol Habits | Boolean | True / False |
| Smoking Habits | Boolean | True / False |
| Betel Quid Chewing | Boolean | True / False |

### Stage 5 — Multi-Modal Classifier

The image feature vector (Stage 3) and metadata feature vector (Stage 4) are concatenated and passed through a 4-layer fully connected network with GeLU activation. Final output: **Malignant** or **Benign** (86% precision, F1 = 82%).

Using both modalities outperforms either alone — image-only F1 was 74%, confirming that multi-modality adds meaningful signal.

### Stage 6 — Cancer Stage Classifier

If Stage 5 returns Malignant, an **InceptionV4** model (ImageNet-initialized) further classifies the lesion:
- **Early stage / OPMD**
- **Late stage cancer**

The training distribution was balanced to 48% OPMD : 52% late-stage using data augmentation. Final precision: 83%, AUC: 0.88.

---

## Datasets

Four datasets were combined to produce:
- **Segmentation dataset:** 3,412 images
- **Classification dataset:** 4,364 images

All images were resized to **512×512** (black-padding to preserve aspect ratio) and pixel values normalized to [0, 1]. Dynamic data augmentation was applied per mini-batch each epoch (horizontal/vertical flips, 90° rotations, random shifts, scaling, Gaussian blur, emboss, color jitter, gamma correction).

| Dataset | Source | Size | Used for |
|---|---|---|---|
| Piyarathne et al. | University of Peradeniya | 3,000+ images, 700+ patients, with oral cavity & lesion masks | Segmentation + classification |
| Jiang et al. (Dr. Renkai Wu) | Shanghai University | 900+ professionally segmented lesion images | Classification |
| "ORAL CANCER DATASET" | Kaggle | ~500 images (manually reviewed) | Augmentation of classification set |
| "Oral Lesions: Malignancy Detection Dataset" | Kaggle | ~500 images (manually reviewed & re-annotated) | Augmentation of classification set |

> For dataset access, contact the repository owner at **joshikdevelop@gmail.com**.

---

## Project Structure

```
OralScan/
├── Research Paper Preprint.pdf
├── poster.pdf
│
├── AI_Training/                  # Training notebooks and scripts
│   ├── README.md                 # What each file does
│   └── DATASETS.md               # Dataset sources, terms and layout
│
├── backend/                      # Python inference server
│   ├── server.py                 # Flask-SocketIO server used by the app
│   ├── roi_segmentation.py       # Image formatting + U-Net inference
│   ├── models.py                 # Pydantic data models (MetaData, QueueObject)
│   ├── main.py                   # Test client for a planned /diagnosis endpoint
│   ├── worker.py                 # Empty placeholder for a queue worker
│   └── requirements.txt
│
├── Frontend/                     # Flutter mobile app
│   ├── README.md                 # Setup and prototype status
│   └── lib/                      # models/, pages/, widgets/
│
├── media_coverage/               # Press, awards and official links
│
├── graphs/                       # Plotting scripts
│   └── output/                   # Rendered graphs
│
├── results/
│   ├── figures/                  # From the paper and notebooks
│   ├── training_logs/            # Per-epoch metrics
│   └── dataset_summary.csv
│
└── weights/                      # Model architecture, training config, weight status
```

---

## Mobile Application

The Flutter app is built for **iOS and Android**, with project files for web, macOS, Windows and Linux. All heavy computation runs on the backend, so the app has no GPU or hardware requirements.

### User Flow

1. **Reports Screen** — dashboard showing past diagnosis history with date, confidence score, and lesion counts (cancerous / OPMD / benign).
2. **Camera Screen** — capture one or more intraoral photographs using the device camera (front/back toggle). An in-app guide explains correct scan technique.
3. **Metadata Screen** — review captured images and enter patient risk factors (gender, age 18–100, smoking, alcohol, betel quid). Tapping **Diagnose** base64-encodes the image and emits it to the backend over a WebSocket.
4. **Report Screen** — shows the segmented oral cavity, the highlighted overlay, and a confidence value (a placeholder for now).
5. **Resources Screen** — educational content about oral cancer.
6. **Account / Payment Screens** — user profile and subscription management.

### Frontend Dependencies

| Package | Version | Purpose |
|---|---|---|
| `camera` | ^0.11.1 | Device camera access |
| `socket_io_client` | ^3.1.1 | Real-time WebSocket communication with backend |
| `google_fonts` | ^6.3.2 | Typography |
| `intl` | ^0.20.2 | Date formatting |
| `url_launcher` | ^6.1.12 | Open resource links |

### Running the Frontend

```bash
cd Frontend
flutter pub get
flutter run
```

---

## Backend

The Python backend receives images from the mobile app over **Socket.IO**, runs ROI segmentation, and returns the result. The other pipeline stages are not connected to it yet.

```bash
cd backend
pip install -r requirements.txt
python server.py   # port 8080; needs roi_segmentation.h5, see ../weights
```

### Communication Protocol

**WebSocket event: `segment` (client → server)**
```json
{
  "image": "<base64-encoded PNG>"
}
```

**WebSocket event: `segmented_images` (server → client)**
```json
{
  "cropped_image": "<base64-encoded PNG of the oral cavity>",
  "highlighted_image": "<base64-encoded PNG with overlay>"
}
```

**WebSocket event: `error` (server → client)**
```json
{
  "message": "No mouth found or image too saturated"
}
```

**Planned REST endpoint: `POST /diagnosis`** (used by the test client `main.py`; no server code yet)
```json
{
  "image_sha256": "<base64-encoded PNG>",
  "meta_data": {
    "age": 45,
    "isMale": true,
    "drinksAlchohol": false,
    "betelQuid": false,
    "smokes": true
  }
}
```

### Key Backend Components

| File | Role |
|---|---|
| `roi_segmentation.py` | Formats image to 512×512 on a black canvas; loads `roi_segmentation.h5`; runs U-Net prediction; returns the cropped oral cavity and a highlighted overlay |
| `server.py` | Flask-SocketIO server on port 8080, advertised on the local network over mDNS |
| `models.py` | `MetaData` and `QueueObject` Pydantic models for serialization |
| `worker.py` | Empty placeholder for a queue worker |

### Backend Dependencies

- Python 3.x
- TensorFlow / Keras
- OpenCV (`cv2`)
- `segmentation-models` (Qubvel) — U-Net with backbone support
- Albumentations — dynamic data augmentation during training
- XGBoost — metadata feature encoding
- Pydantic
- Socket.IO server

---

## Training Infrastructure

Models were trained on **Google Colab (T4 TPU)**. Training data and annotated masks were stored on **Google Drive**. All models were built and trained using **TensorFlow/Keras** with the `segmentation-models` library for U-Net variants.

---

## Limitations

- **Dataset diversity:** Training data predominantly sourced from South Asian and North American populations, which may introduce demographic bias.
- **Dataset size:** As a high school research project, access to large proprietary clinical datasets was not possible.
- **Novelty of multi-modality:** Much of the mathematics behind multi-modal fusion is still an active research area; some aspects could not be fully explored.

---

## Future Work

- Testing alternative segmentation architectures (Mask-RCNN, Rapid Random Forests) for oral cavity and lesion segmentation.
- Comparing early-stage vs. late-stage multi-modal fusion strategies.
- Benchmarking against existing architectures on common datasets (breast cancer, tuberculosis, glaucoma).
- Expanding the dataset to cover more diverse patient demographics.
- Applying the OralScan architecture to Gingivitis (peritonitis) early detection.

---

## Contact

For questions about the research, the trained model weights, or access to the compiled dataset:

**joshikdevelop@gmail.com**
