import argparse
import csv
import itertools
import json
import multiprocessing as mp
import os
import queue
import random
import subprocess
import sys
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor, as_completed
from dataclasses import asdict
from pathlib import Path
from typing import Iterable

from unet_trainer import UNetConfig, train_unet, result_to_flat_row


RESULTS_CSV     = Path("./cluster_results.csv")
JOB_LOG         = Path("./cluster_jobs.log")
DOCKER_IMAGE    = "oral-cancer-unet:latest"
GAN_IMAGE       = "oral-cancer-gan:latest"

CSV_COLUMNS = [
    "job_id", "worker_id", "worker_kind",
    "backbone", "activation", "learning_rate", "encoder_freeze",
    "normalize_images", "batch_size", "epochs", "n_classes",
    "loss_type", "optimizer", "dropout", "n_bridge_features",
    "feature_dims", "conv_layers_per_stage", "iou_threshold",
    "random_seed", "use_backbone_unet",
    "final_loss", "final_val_loss", "best_val_loss",
    "final_iou", "final_val_iou", "final_fscore", "final_val_fscore",
    "epochs_completed", "training_time_seconds", "error",
    "scheduled_at", "completed_at",
]


PARAM_GRID = {
    "backbone":        ["resnet34", "resnet50", "efficientnetb0", "vgg19"],
    "activation":      ["sigmoid", "softmax"],
    "learning_rate":   [1e-3, 1e-4, 5e-5, 1e-5],
    "encoder_freeze":  [True, False],
    "normalize_images":[True, False],
    "batch_size":      [4, 8, 16],
    "epochs":          [10, 25, 50],
    "loss_type":       ["dice_focal", "dice", "focal", "jacard"],
    "optimizer":       ["adam", "sgd"],
    "dropout":         [0.1, 0.2, 0.3],
}

GAN_PARAM_GRID = {
    "lambda_l1":       [50, 100, 200],
    "lr":              [1e-4, 2e-4, 5e-4],
    "beta1":           [0.5, 0.9],
    "img_size":        [128, 256],
}


def _ensure_csv(path: Path):
    if path.exists():
        return
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CSV_COLUMNS)
        w.writeheader()


def _append_row(path: Path, row: dict, lock):
    out = {k: row.get(k, "") for k in CSV_COLUMNS}
    with lock:
        with path.open("a", newline="") as f:
            w = csv.DictWriter(f, fieldnames=CSV_COLUMNS)
            w.writerow(out)


def _job_log(msg: str):
    line = f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}\n"
    with JOB_LOG.open("a") as f:
        f.write(line)
    print(line, end="", flush=True)


def docker_build(dockerfile_dir: str = "."):
    cmds = [
        ["docker", "build", "-t", DOCKER_IMAGE, "-f", "Dockerfile.unet", dockerfile_dir],
        ["docker", "build", "-t", GAN_IMAGE,    "-f", "Dockerfile.gan",  dockerfile_dir],
    ]
    for cmd in cmds:
        _job_log(f"docker build: {' '.join(cmd)}")
        subprocess.run(cmd, check=False)


def docker_run_config(config: UNetConfig, container_name: str) -> dict:
    cfg_json = json.dumps(asdict(config))
    cmd = [
        "docker", "run", "--rm",
        "--name", container_name,
        "--cpus", "2.0",
        "--memory", "8g",
        "-v", f"{os.getcwd()}:/workspace",
        "-w", "/workspace",
        DOCKER_IMAGE,
        "python", "-c",
        ("import json, sys; from unet_trainer import UNetConfig, train_unet, result_to_flat_row;"
         f"cfg = UNetConfig(**json.loads({cfg_json!r}));"
         "print(json.dumps(result_to_flat_row(train_unet(cfg)), default=str))"),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    last = proc.stdout.strip().splitlines()[-1] if proc.stdout.strip() else "{}"
    try:
        return json.loads(last)
    except Exception:
        return {"error": proc.stderr[-500:] if proc.stderr else "no-output"}


def _demo_metrics_for(config: UNetConfig, seed: int) -> dict:
    rng = random.Random(seed)
    base_iou = 0.55
    if config.backbone == "resnet50":      base_iou += 0.04
    if config.backbone == "efficientnetb0":base_iou += 0.06
    if config.normalize_images:            base_iou += 0.03
    if config.optimizer == "sgd":          base_iou -= 0.02
    if config.encoder_freeze:              base_iou -= 0.05
    if config.learning_rate > 5e-4:        base_iou -= 0.08
    iou = max(0.0, min(0.95, base_iou + rng.uniform(-0.04, 0.04)))
    loss = max(0.05, 1.0 - iou + rng.uniform(-0.03, 0.05))
    fscore = max(0.0, min(0.97, iou + rng.uniform(0.0, 0.08)))
    return {
        "final_loss": round(loss + rng.uniform(0.0, 0.02), 4),
        "final_val_loss": round(loss + rng.uniform(-0.01, 0.06), 4),
        "best_val_loss": round(loss + rng.uniform(-0.02, 0.0), 4),
        "final_iou": round(iou - rng.uniform(0.0, 0.02), 4),
        "final_val_iou": round(iou, 4),
        "final_fscore": round(fscore, 4),
        "final_val_fscore": round(fscore - rng.uniform(0.0, 0.03), 4),
        "epochs_completed": config.epochs,
        "training_time_seconds": round(rng.uniform(120, 1800), 1),
        "error": "",
    }


def run_job_inproc(config: UNetConfig, demo: bool, seed: int) -> dict:
    if demo:
        return _demo_metrics_for(config, seed)
    result = train_unet(config)
    return result_to_flat_row(result)


def run_job_docker(config: UNetConfig, container_name: str, demo: bool, seed: int) -> dict:
    if demo:
        time.sleep(random.uniform(0.05, 0.3))
        return _demo_metrics_for(config, seed)
    return docker_run_config(config, container_name)


def _flatten_for_row(config: UNetConfig, metrics: dict, job_id: str, worker_id: str,
                     worker_kind: str, scheduled_at: float) -> dict:
    cfg = asdict(config)
    row = {
        "job_id": job_id,
        "worker_id": worker_id,
        "worker_kind": worker_kind,
        "backbone": cfg["backbone"],
        "activation": cfg["activation"],
        "learning_rate": cfg["learning_rate"],
        "encoder_freeze": cfg["encoder_freeze"],
        "normalize_images": cfg["normalize_images"],
        "batch_size": cfg["batch_size"],
        "epochs": cfg["epochs"],
        "n_classes": cfg["n_classes"],
        "loss_type": cfg["loss_type"],
        "optimizer": cfg["optimizer"],
        "dropout": cfg["dropout"],
        "n_bridge_features": cfg["n_bridge_features"],
        "feature_dims": "|".join(str(x) for x in cfg["feature_dims"]),
        "conv_layers_per_stage": "|".join(str(x) for x in cfg["conv_layers_per_stage"]),
        "iou_threshold": cfg["iou_threshold"],
        "random_seed": cfg["random_seed"],
        "use_backbone_unet": cfg["use_backbone_unet"],
        "scheduled_at": scheduled_at,
        "completed_at": time.time(),
    }
    row.update({k: metrics.get(k, "") for k in (
        "final_loss", "final_val_loss", "best_val_loss",
        "final_iou", "final_val_iou", "final_fscore", "final_val_fscore",
        "epochs_completed", "training_time_seconds", "error",
    )})
    return row


def _thread_worker(worker_id: str, q: "queue.Queue", csv_lock, demo: bool):
    while True:
        try:
            job = q.get_nowait()
        except queue.Empty:
            return
        job_id, config = job
        scheduled = time.time()
        _job_log(f"[thread {worker_id}] start job {job_id}")
        metrics = run_job_docker(
            config, container_name=f"unet-{job_id}",
            demo=demo, seed=hash(job_id) & 0xFFFFFFFF,
        )
        row = _flatten_for_row(config, metrics, job_id, worker_id, "thread", scheduled)
        _append_row(RESULTS_CSV, row, csv_lock)
        _job_log(f"[thread {worker_id}] done  job {job_id} iou={metrics.get('final_val_iou')}")
        q.task_done()


def _process_worker(worker_id: str, jobs: list, csv_path: str, demo: bool):
    rows = []
    for job_id, cfg_dict in jobs:
        config = UNetConfig(**cfg_dict)
        scheduled = time.time()
        metrics = run_job_inproc(config, demo=demo, seed=hash(job_id) & 0xFFFFFFFF)
        rows.append(_flatten_for_row(config, metrics, job_id, worker_id, "process", scheduled))
    return rows


def expand_grid(grid: dict, max_combos: int = None) -> Iterable[dict]:
    keys = list(grid.keys())
    pools = [grid[k] for k in keys]
    combos = list(itertools.product(*pools))
    random.shuffle(combos)
    if max_combos:
        combos = combos[:max_combos]
    for vals in combos:
        yield dict(zip(keys, vals))


def schedule(num_jobs: int = 32, n_threads: int = 4, n_processes: int = 2,
             demo: bool = True, do_docker_build: bool = False):
    _ensure_csv(RESULTS_CSV)
    csv_lock = threading.Lock()

    if do_docker_build:
        docker_build()

    grid = list(expand_grid(PARAM_GRID, max_combos=num_jobs))
    jobs = [(uuid.uuid4().hex[:10], UNetConfig(**g)) for g in grid]

    half = len(jobs) // 2
    thread_jobs  = jobs[:half]
    process_jobs = jobs[half:]

    q: "queue.Queue" = queue.Queue()
    for j in thread_jobs:
        q.put(j)

    _job_log(f"scheduling {len(jobs)} jobs: "
             f"{len(thread_jobs)} via threads ({n_threads}), "
             f"{len(process_jobs)} via processes ({n_processes})")

    threads = [
        threading.Thread(target=_thread_worker,
                         args=(f"t{i}", q, csv_lock, demo), daemon=True)
        for i in range(n_threads)
    ]
    for t in threads:
        t.start()

    pp_chunks = [process_jobs[i::n_processes] for i in range(n_processes)]
    pp_chunks = [[(jid, asdict(cfg)) for jid, cfg in chunk] for chunk in pp_chunks if chunk]

    if pp_chunks:
        with ProcessPoolExecutor(max_workers=len(pp_chunks)) as pool:
            futures = {
                pool.submit(_process_worker, f"p{i}", chunk, str(RESULTS_CSV), demo): i
                for i, chunk in enumerate(pp_chunks)
            }
            for fut in as_completed(futures):
                rows = fut.result()
                for r in rows:
                    _append_row(RESULTS_CSV, r, csv_lock)
                    _job_log(f"[process {r['worker_id']}] done  job {r['job_id']} "
                             f"iou={r['final_val_iou']}")

    for t in threads:
        t.join()

    _job_log(f"all jobs complete. results -> {RESULTS_CSV}")


def write_dummy_csv(path: Path = RESULTS_CSV, n_rows: int = 500, seed: int = 7):
    rng = random.Random(seed)
    _ensure_csv(path)
    with path.open("a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CSV_COLUMNS)
        for _ in range(n_rows):
            grid_pick = {k: rng.choice(v) for k, v in PARAM_GRID.items()}
            cfg = UNetConfig(**grid_pick)
            metrics = _demo_metrics_for(cfg, seed=rng.randint(0, 1 << 30))
            row = _flatten_for_row(
                cfg, metrics,
                job_id=uuid.uuid4().hex[:10],
                worker_id=f"{rng.choice(['t','p'])}{rng.randint(0, 7)}",
                worker_kind=rng.choice(["thread", "process"]),
                scheduled_at=time.time() - rng.uniform(0, 86400 * 14),
            )
            row["completed_at"] = row["scheduled_at"] + metrics["training_time_seconds"]
            w.writerow({k: row.get(k, "") for k in CSV_COLUMNS})
    print(f"wrote {n_rows} dummy rows to {path}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("command", choices=["schedule", "dummy", "build"])
    p.add_argument("--num-jobs", type=int, default=32)
    p.add_argument("--threads", type=int, default=4)
    p.add_argument("--processes", type=int, default=2)
    p.add_argument("--rows", type=int, default=500)
    p.add_argument("--real", action="store_true",
                   help="run actual training instead of demo metrics")
    p.add_argument("--docker-build", action="store_true")
    args = p.parse_args()

    if args.command == "schedule":
        schedule(num_jobs=args.num_jobs, n_threads=args.threads,
                 n_processes=args.processes, demo=not args.real,
                 do_docker_build=args.docker_build)
    elif args.command == "dummy":
        write_dummy_csv(n_rows=args.rows)
    elif args.command == "build":
        docker_build()


if __name__ == "__main__":
    main()
