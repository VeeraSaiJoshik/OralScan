# Training code

| File | Purpose |
|---|---|
| `Oral_Cancer_UNet.ipynb` | U-Net lesion segmentation: data prep, training, saved logs and plots |
| `Classification_Model_Data_Processing.ipynb` | Builds the lesion crop dataset from AutoOral and Peradeniya images |
| `Classification_Model_Data_Processing_V2.ipynb` | Same, plus a large/small lesion split. The split cell has no saved output. |
| `unet_trainer.py` | Script version of the U-Net training |
| `cluster_orchestrator.py` | Schedules hyperparameter sweeps in Docker. Runs in demo mode unless `--real` is passed. |
| `GaN.py` | pix2pix-style GAN for synthetic face images from lesion and cavity inputs |
| `roboflow_pipeline.py`, `format_aerial_data.py`, `roi_data_preperation.py`, `classification_data_preperation.py`, `data_preperation.py` | Dataset conversion and preparation |
| `data_parsing.py`, `data_splitting.py`, `image_processor.py`, `models.py`, `sanity_check.py` | Shared parsing, splitting, image and checking helpers |
| `Dockerfile.unet`, `Dockerfile.gan` | Images for the two training jobs |

Dataset sources and layout: [`DATASETS.md`](DATASETS.md). Results: [`../results`](../results).

## `cluster_results.csv` is synthetic

Its 750 rows come from the orchestrator's `dummy`/demo mode, which generates scores from a formula plus random noise (`_demo_metrics_for`) to test scheduling and logging. No model was trained to produce them. Don't cite them as results.

Run `python cluster_orchestrator.py schedule --real` to collect real ones.
