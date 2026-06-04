import os
import time
import json
import random
from dataclasses import dataclass, field, asdict
from typing import Optional

import numpy as np

os.environ.setdefault("SM_FRAMEWORK", "tf.keras")
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")


@dataclass
class UNetConfig:
    backbone: str = "resnet34"
    activation: str = "sigmoid"
    learning_rate: float = 1e-4
    encoder_freeze: bool = False
    normalize_images: bool = True
    batch_size: int = 8
    epochs: int = 25
    n_classes: int = 2
    class_weights: tuple = (0.1, 0.9)
    loss_type: str = "dice_focal"
    focal_weight: float = 1.0
    optimizer: str = "adam"
    momentum: float = 0.8
    sgd_decay: float = 0.0
    sgd_nesterov: bool = False
    conv_layers_per_stage: tuple = (2, 2, 2)
    feature_dims: tuple = (32, 64, 128)
    n_bridge_features: int = 1024
    dropout: float = 0.1
    input_image_dims: tuple = (512, 512, 3)
    train_split: float = 0.8
    val_split: float = 0.1
    test_split: float = 0.1
    random_seed: int = 42
    iou_threshold: float = 0.5
    fscore_threshold: float = 0.5
    image_categories: tuple = ("OCA", "OPMD", "Benign", "Healthy")
    base_path: str = "/Volumes/Gunas/Oral_Cancer"
    use_backbone_unet: bool = True
    augment: bool = False
    early_stopping_patience: Optional[int] = None
    extra: dict = field(default_factory=dict)


@dataclass
class UNetResult:
    config: dict
    final_loss: float
    final_val_loss: float
    best_val_loss: float
    final_iou: float
    final_val_iou: float
    final_fscore: float
    final_val_fscore: float
    epochs_completed: int
    training_time_seconds: float
    history: dict
    error: Optional[str] = None


def _set_seeds(seed: int):
    random.seed(seed)
    np.random.seed(seed)
    try:
        import tensorflow as tf
        tf.random.set_seed(seed)
    except Exception:
        pass


def _build_optimizer(cfg: UNetConfig):
    from tensorflow.keras.optimizers import Adam, SGD
    if cfg.optimizer.lower() == "sgd":
        return SGD(
            learning_rate=cfg.learning_rate,
            momentum=cfg.momentum,
            nesterov=cfg.sgd_nesterov,
        )
    return Adam(learning_rate=cfg.learning_rate)


def _build_loss(cfg: UNetConfig):
    import segmentation_models as sm
    weights = np.array(list(cfg.class_weights), dtype=np.float32)
    if cfg.loss_type == "dice":
        return sm.losses.DiceLoss(class_weights=weights)
    if cfg.loss_type == "focal":
        return sm.losses.CategoricalFocalLoss()
    if cfg.loss_type == "jacard":
        return sm.losses.JaccardLoss(class_weights=weights)
    return sm.losses.DiceLoss(class_weights=weights) + (
        cfg.focal_weight * sm.losses.CategoricalFocalLoss()
    )


def _build_backbone_unet(cfg: UNetConfig):
    import segmentation_models as sm
    return sm.Unet(
        cfg.backbone,
        encoder_weights="imagenet",
        classes=cfg.n_classes,
        activation=cfg.activation,
        encoder_freeze=cfg.encoder_freeze,
    )


def _build_custom_unet(cfg: UNetConfig):
    from tensorflow import keras
    from tensorflow.keras import layers

    def conv_block(x, dims):
        x = layers.Conv2D(dims, (3, 3), padding="same")(x)
        x = layers.Dropout(cfg.dropout)(x)
        return layers.Activation("relu")(x)

    def conv_layer(x, dims, n):
        for _ in range(n):
            x = conv_block(x, dims)
        return x

    inputs = layers.Input(cfg.input_image_dims)
    x = inputs
    skips = []
    for n_blocks, dims in zip(cfg.conv_layers_per_stage, cfg.feature_dims):
        x = conv_layer(x, dims, n_blocks)
        skips.append(x)
        x = layers.MaxPool2D((2, 2))(x)

    x = conv_block(x, cfg.n_bridge_features)

    for n_blocks, dims, skip in zip(
        cfg.conv_layers_per_stage[::-1],
        cfg.feature_dims[::-1],
        skips[::-1],
    ):
        x = layers.Conv2DTranspose(dims, (2, 2), strides=2, padding="same")(x)
        x = layers.Concatenate()([x, skip])
        x = conv_layer(x, dims, n_blocks)

    out_channels = 1 if cfg.activation == "sigmoid" else cfg.n_classes
    output = layers.Conv2D(out_channels, 1, padding="same", activation=cfg.activation)(x)
    return keras.Model(inputs=inputs, outputs=output, name="UNet")


def _load_data(cfg: UNetConfig):
    bp = cfg.base_path
    train_imgs  = np.load(f"{bp}/Oral-Segmentation/Image/roi_tensor_train.npy")
    test_imgs   = np.load(f"{bp}/Oral-Segmentation/Image/roi_tensor_test.npy")
    train_masks = np.load(f"{bp}/Oral-Segmentation/Mask/tensor_train.npy")
    test_masks  = np.load(f"{bp}/Oral-Segmentation/Mask/tensor_test.npy")

    if cfg.normalize_images:
        train_imgs = train_imgs.astype(np.float32) / 255.0
        test_imgs  = test_imgs.astype(np.float32) / 255.0

    return train_imgs, train_masks, test_imgs, test_masks


def _prep_masks(masks, cfg: UNetConfig):
    from tensorflow import keras
    if cfg.activation == "sigmoid" and cfg.use_backbone_unet:
        return keras.utils.to_categorical(masks, num_classes=cfg.n_classes)
    if cfg.activation == "softmax":
        return keras.utils.to_categorical(masks, num_classes=cfg.n_classes)
    return masks.astype(np.float32)


def train_unet(config: UNetConfig) -> UNetResult:
    _set_seeds(config.random_seed)
    started = time.time()

    try:
        import segmentation_models as sm
        from tensorflow.keras import callbacks

        train_imgs, train_masks, test_imgs, test_masks = _load_data(config)

        if config.use_backbone_unet:
            preprocess = sm.get_preprocessing(config.backbone)
            train_imgs = preprocess(train_imgs)
            test_imgs  = preprocess(test_imgs)
            model = _build_backbone_unet(config)
        else:
            model = _build_custom_unet(config)

        train_masks_p = _prep_masks(train_masks, config)
        test_masks_p  = _prep_masks(test_masks,  config)

        optimizer = _build_optimizer(config)
        loss = _build_loss(config)
        metrics = [
            sm.metrics.IOUScore(threshold=config.iou_threshold),
            sm.metrics.FScore(threshold=config.fscore_threshold),
        ]
        model.compile(optimizer=optimizer, loss=loss, metrics=metrics)

        callback_funcs = []
        if config.early_stopping_patience:
            callback_funcs.append(callbacks.EarlyStopping(
                monitor="val_loss",
                patience=config.early_stopping_patience,
                restore_best_weights=True,
            ))

        results = model.fit(
            train_imgs, train_masks_p,
            batch_size=config.batch_size,
            epochs=config.epochs,
            verbose=0,
            validation_data=(test_imgs, test_masks_p),
            callbacks=callback_funcs,
        )

        h = {k: [float(x) for x in v] for k, v in results.history.items()}
        iou_key   = next((k for k in h if k.startswith("iou_score") and "val" not in k), None)
        val_iou_k = next((k for k in h if k.startswith("val_iou_score")), None)
        f_key     = next((k for k in h if k.startswith("f1") and "val" not in k or k.startswith("f-score")), None)
        val_f_k   = next((k for k in h if k.startswith("val_f1") or k.startswith("val_f-score")), None)

        return UNetResult(
            config=asdict(config),
            final_loss=h["loss"][-1],
            final_val_loss=h["val_loss"][-1],
            best_val_loss=min(h["val_loss"]),
            final_iou=h[iou_key][-1] if iou_key else float("nan"),
            final_val_iou=h[val_iou_k][-1] if val_iou_k else float("nan"),
            final_fscore=h[f_key][-1] if f_key else float("nan"),
            final_val_fscore=h[val_f_k][-1] if val_f_k else float("nan"),
            epochs_completed=len(h["loss"]),
            training_time_seconds=time.time() - started,
            history=h,
        )

    except Exception as exc:
        return UNetResult(
            config=asdict(config),
            final_loss=float("nan"),
            final_val_loss=float("nan"),
            best_val_loss=float("nan"),
            final_iou=float("nan"),
            final_val_iou=float("nan"),
            final_fscore=float("nan"),
            final_val_fscore=float("nan"),
            epochs_completed=0,
            training_time_seconds=time.time() - started,
            history={},
            error=f"{type(exc).__name__}: {exc}",
        )


def result_to_flat_row(result: UNetResult) -> dict:
    row = dict(result.config)
    row.update({
        "final_loss": result.final_loss,
        "final_val_loss": result.final_val_loss,
        "best_val_loss": result.best_val_loss,
        "final_iou": result.final_iou,
        "final_val_iou": result.final_val_iou,
        "final_fscore": result.final_fscore,
        "final_val_fscore": result.final_val_fscore,
        "epochs_completed": result.epochs_completed,
        "training_time_seconds": result.training_time_seconds,
        "error": result.error or "",
    })
    return row


if __name__ == "__main__":
    cfg = UNetConfig()
    res = train_unet(cfg)
    print(json.dumps(result_to_flat_row(res), default=str, indent=2))
