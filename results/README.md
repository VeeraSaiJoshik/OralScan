# Results

Every file here says where it came from. "Paper" means `Research Paper Preprint.pdf`; "notebook" means `AI_Training/Oral_Cancer_UNet.ipynb`.

## Reported in the paper

| Stage | Reported | Figure |
|---|---|---|
| Oral cavity (ROI) segmentation | F1 98% | [training curves](figures/paper/roi_segmentation_training.png) |
| Lesion segmentation, ROI input | F1 82% | [F1](figures/paper/lesion_segmentation_roi_input_f1.png), [loss](figures/paper/lesion_segmentation_roi_input_loss.png) |
| Lesion segmentation, raw input | Overfits | [loss](figures/paper/lesion_segmentation_raw_input_loss.png) |
| Cancer classification, image only | F1 74% | [curves and confusion matrix](figures/paper/image_only_classifier_results.png) |
| Cancer classification, multimodal | F1 82%, precision 86% | [confusion matrix](figures/paper/multimodal_classifier_confusion_matrix.png), [loss](figures/paper/multimodal_classifier_loss.png), [comparison by input type](figures/paper/modality_comparison_f1.png) |
| Cancer stage | Precision 83%, AUC 0.88 | [curves, ROC and confusion matrix](figures/paper/stage_classifier_results.png) |

The ISEF poster and the [official ISEF abstract](https://abstracts.societyforscience.org/Home/FullAbstract?ProjectId=26597) report a different set of F1 scores: 97% (ROI), 93% (lesion), 91% (cancer) and 84% (stage).

### Recomputed from the confusion matrices

Calculated from the counts printed in the paper's figures, with class 0 (cancerous in the preprocessing notebook) as the positive class. That choice is consistent with the paper's reported scores, except that multimodal precision comes out at 84%, not 86%. This only checks the arithmetic; the predictions behind the matrices are not in this repository.

| Model | Images | Accuracy | Precision | Recall | F1 |
|---|---|---|---|---|---|
| Image only | 3,000 | 67.0% | 72.2% | 75.3% | 73.7% |
| Multimodal | 4,997 | 83.6% | 84.2% | 80.9% | 82.5% |
| Stage | 2,998 | 87.8% | 83.3% | 85.7% | 84.5% |

## Exploratory training logs

[`training_logs/`](training_logs) has per-epoch metrics parsed from the notebook's saved output: two 50-epoch ResNet34 U-Net runs for lesion segmentation (batch size 8, learning rate 1e-4, dice + focal loss).

| Run | Best validation F1 | Final validation F1 | Final training F1 |
|---|---|---|---|
| [Encoder trainable](training_logs/resnet34_unfrozen.csv) | 0.62 (epoch 3) | 0.54 | 0.95 |
| [Encoder frozen](training_logs/resnet34_frozen_encoder.csv) | 0.61 (epoch 4) | 0.56 | 0.86 |

![Training and validation F1](../graphs/output/unet_training_f1.png)

Both runs overfit. They are not the runs behind the paper's 82% figure, whose logs are not in this repository.

[`figures/notebook/`](figures/notebook) has the loss plots saved in the notebook, plus the AutoOral mask-size histogram from `Classification_Model_Data_Processing.ipynb`.

## Dataset summary

[`dataset_summary.csv`](dataset_summary.csv) has aggregate counts from the Peradeniya dataset's own CSV files. The class and betel quid percentages differ from the chart in the paper; these are the values in the source files.

![Dataset distribution](../graphs/output/dataset_distribution.png)

## Not included

- `AI_Training/cluster_results.csv` is **synthetic**. The orchestrator's demo mode generated it to test job scheduling, so its scores are not experimental results.
- The paper's multimodal F1 curve is left out until its source log is confirmed.
- Training logs for the ROI, classification and stage models are not available.
