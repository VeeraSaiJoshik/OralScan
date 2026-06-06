from data_parsing import parseAnnotationData, parseImageWiseData
from models import ImageMetaData
import random
import math
from collections import defaultdict

def split_list(image_category, train, val, test):
  image_wise_data: list[ImageMetaData] = parseImageWiseData()
  image_wise_data: list[ImageMetaData] = parseAnnotationData(image_wise_data)

  print("This is the len ", image_category, len(image_wise_data))

  original_list = list(
      filter(lambda image : image.imageCategory == image_category, image_wise_data)
  )

  random.shuffle(original_list)
  images_count = len(original_list)

  return [
      original_list[math.floor(images_count * test) + math.floor(images_count * val):],
      original_list[:math.floor(images_count * val)],
      original_list[math.floor(images_count * val):math.floor(images_count * test) + math.floor(images_count * val)],
  ]

def list_similarity_check(images):
  l1 = images[0]
  l2 = images[1]
  l3 = images[2]

  common_elements_1 = len(set(l1).intersection(set(l2)))
  common_elements_2 = len(set(l1).intersection(set(l3)))
  common_elements_3 = len(set(l2).intersection(set(l3)))

  return common_elements_1 + common_elements_2 + common_elements_3

def split_train_val_test(train = 0.8, val = 0.1, test = 0.1):
  validation_val = 0.1 if val == -1 else val
  train_val = train - 0.1 if val == -1 else train

  oca_list = split_list("OCA", train_val, validation_val, test)
  opmd_list = split_list("OPMD", train_val, validation_val, test)
  benign_list = split_list("Benign", train_val, validation_val, test)
  healthy_list = split_list("Healthy", train_val, validation_val, test)

  train_list = oca_list[0] + opmd_list[0] + benign_list[0] + healthy_list[0]
  val_list = oca_list[1] + opmd_list[1] + benign_list[1] + healthy_list[1]
  test_list = oca_list[2] + opmd_list[2] + benign_list[2] + healthy_list[2]

  if val == - 1 :
      train_list = train_list + val_list
      val_list = []

  return train_list, test_list, val_list


def _image_lesion_ratio(img: ImageMetaData, use_image_dims: bool = False) -> float:
    lesion_area = sum(a.area for a in img.annotations if a.type == 1)
    if lesion_area <= 0:
        return 0.0

    if use_image_dims:
        try:
            w, h = img.get_image_dims()
            denom = float(w * h)
        except Exception:
            denom = 0.0
    else:
        denom = 0.0
        for a in img.annotations:
            if a.type == 2 and len(a.bbox) == 4:
                denom = float(a.bbox[2] * a.bbox[3])
                break
        if denom <= 0:
            xs, ys = [], []
            for a in img.annotations:
                if len(a.bbox) == 4:
                    x, y, w, h = a.bbox
                    xs += [x, x + w]; ys += [y, y + h]
            if xs and ys:
                denom = float((max(xs) - min(xs)) * (max(ys) - min(ys)))

    if denom <= 0:
        return 0.0
    return min(1.0, lesion_area / denom)


def _quantile_buckets(values: list, n_buckets: int) -> list:
    if not values:
        return []
    sorted_vals = sorted(values)
    n = len(sorted_vals)
    edges = [sorted_vals[min(n - 1, math.floor(n * (i + 1) / n_buckets))]
             for i in range(n_buckets - 1)]

    def bucket_of(v):
        for i, e in enumerate(edges):
            if v <= e:
                return i
        return n_buckets - 1

    return [bucket_of(v) for v in values]


def split_train_val_test_ratio_balanced(train=0.8, val=0.1, test=0.1,
                                        n_ratio_buckets=4,
                                        use_image_dims=False,
                                        seed=None):
    if seed is not None:
        random.seed(seed)

    validation_val = 0.1 if val == -1 else val
    train_val = train - 0.1 if val == -1 else train

    image_wise_data: list[ImageMetaData] = parseImageWiseData()
    image_wise_data = parseAnnotationData(image_wise_data)

    categories = ("OCA", "OPMD", "Benign", "Healthy")
    train_list, val_list, test_list = [], [], []

    per_image_ratio = {id(img): _image_lesion_ratio(img, use_image_dims)
                       for img in image_wise_data}

    for category in categories:
        cat_imgs = [img for img in image_wise_data if img.imageCategory == category]
        if not cat_imgs:
            continue

        ratios = [per_image_ratio[id(img)] for img in cat_imgs]
        buckets = _quantile_buckets(ratios, n_ratio_buckets)

        cells = defaultdict(list)
        for img, b in zip(cat_imgs, buckets):
            cells[b].append(img)

        print(f"[balanced split] {category}: "
              f"{len(cat_imgs)} imgs, mean ratio={sum(ratios)/len(ratios):.4f}, "
              f"buckets={ {k: len(v) for k, v in sorted(cells.items())} }")

        for bucket_imgs in cells.values():
            random.shuffle(bucket_imgs)
            n = len(bucket_imgs)
            n_val   = math.floor(n * validation_val)
            n_test  = math.floor(n * test)
            val_list  += bucket_imgs[:n_val]
            test_list += bucket_imgs[n_val:n_val + n_test]
            train_list += bucket_imgs[n_val + n_test:]

    if val == -1:
        train_list = train_list + val_list
        val_list = []

    def pool_mean(pool):
        if not pool:
            return float("nan")
        return sum(per_image_ratio[id(img)] for img in pool) / len(pool)

    print(f"[balanced split] mean lesion ratio  train={pool_mean(train_list):.4f}  "
          f"val={pool_mean(val_list):.4f}  test={pool_mean(test_list):.4f}")

    return train_list, test_list, val_list