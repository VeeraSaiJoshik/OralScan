# Model weights

**No usable trained weights are in this repository yet.** The only local copy, `roi_segmentation.h5`, is damaged.

## What happened to `roi_segmentation.h5`

The file was saved as UTF-8 text at some point, which replaced every invalid byte with the character `U+FFFD` (bytes `EF BF BD`). About 114 million bytes, 39% of the original, were overwritten. HDF5 can't open it and the weights can't be rebuilt from it.

| | |
|---|---|
| Damaged size | 518,269,249 bytes |
| Estimated original size | about 290 MB |
| SHA-256 of the damaged file | `e224d91f8e5e83a61d7173f612d8f1a5241097ee35c856803f713bcb720ead27` |

## What was recovered

The model description is plain text, so it survived.

- [`roi_unet_architecture.json`](roi_unet_architecture.json): the full model, 199 layers and 24,456,299 parameters. Re-exported in current Keras format.
- [`roi_unet_training_config.json`](roi_unet_training_config.json): Adam, learning rate 1e-4, dice + focal loss, IoU and F1 metrics.

The saved model is a U-Net with a **ResNet34 encoder** and a two-channel sigmoid output. The paper describes the ROI model as a vanilla U-Net; the poster reports a ResNet34 U-Net as the best ROI model, which matches this file.

```python
import keras

with open("weights/roi_unet_architecture.json") as f:
    model = keras.models.model_from_json(f.read())  # untrained
```

Checked with Keras 3.9.0: the model loads and maps a 512×512×3 image to a 512×512×2 mask.

## Restoring the trained model

1. Find an original copy. The training notebook saved models to `<basePath>/models/`, on Google Drive or the external drive used for training. A good file is about 290 MB and starts with bytes `89 48 44 46`.
2. Place it at `backend/roi_segmentation.h5`.
3. To share it, attach it to a GitHub Release. It is over GitHub's 100 MB limit for files in a repository.

Weights for the lesion, classification and stage models were not found locally.
