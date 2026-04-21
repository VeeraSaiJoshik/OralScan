from models import ImageMetaData
import cv2 as cv
import numpy as np
import os

def imshow(image):
  cv.imshow("img", image)
  cv.waitKey(-1)

def resize_image(image, max_size=512):
  height, width = image.shape[:2]

  if width > height:
    scale = max_size / width
  else:
    scale = max_size / height


  new_width = int(width * scale)
  new_height = int(height * scale)

  resized_image = cv.resize(image, (new_width, new_height), interpolation=cv.INTER_AREA)

  return resized_image

def resize_image_tuple(height, width, max_size=512):
  if width > height:
    scale = max_size / width
  else:
    scale = max_size / height

  new_width = int(width * scale)
  new_height = int(height * scale)

  return new_height, new_width

def get_size_distribution(images: list[ImageMetaData], log = False) -> dict:
  dimension_count = {}

  image_count = 1

  for image in images :
    image_dims = image.get_image_dims()
    image_dims_str = str(image_dims).replace("[", "(").replace("]", ")")
    image_dims_str_reverse = str(image_dims[::-1]).replace("[", "(").replace("]", ")")

    if image_dims_str in dimension_count.keys() :
      dimension_count[image_dims_str] += 1
    elif image_dims_str_reverse in dimension_count.keys():
      dimension_count[image_dims_str_reverse] += 1
    else :
      dimension_count[image_dims_str] = 1

    os.system('clear')
    print(image_count)
    if log:
      for key in dimension_count.keys():
        print(key + " : " + str(dimension_count[key]))

    image_count += 1

  if log :
    for key in dimension_count.keys() :
      print(key + " : " + str(dimension_count[key]))

  return dimension_count

def normalize_segmentation_points(segmentation_mask, dims: list[int]):
  width, height = dims
  return [(segmentation_mask[i][0]/width, segmentation_mask[i][1]/height) for i in range(len(segmentation_mask))]

def create_binary_segmentation_mask(img: np.ndarray, mask: list, initial_mask=None):
  height, width, _ = img.shape
  
  mask_img = np.zeros((height, width), dtype=np.uint8) if initial_mask is None else initial_mask
  
  denormalized_points = np.array([[int(pt[0] * width), int(pt[1] * height)] for pt in mask], np.int32)
  denormalized_points = denormalized_points.reshape((-1, 1, 2))

  cv.fillPoly(mask_img, [denormalized_points], 255)

  return mask_img

def place_image_on_black_canvas(img, canvas_size = 512):
  height, width = img.shape[:2]
  if len(img.shape) == 2 :
    img = cv.cvtColor(img, cv.COLOR_GRAY2BGR)

  black_canvas = np.zeros((canvas_size, canvas_size, 3), dtype=np.uint8)

  x_offset = (canvas_size - width) // 2
  y_offset = (canvas_size - height) // 2

  black_canvas[y_offset:y_offset + height, x_offset:x_offset + width] = img

  return black_canvas

def place_image_on_black_canvas_binary(img, canvas_size = 512):
  height, width = img.shape[:2]

  black_canvas = np.zeros((canvas_size, canvas_size), dtype=np.uint8)

  x_offset = (canvas_size - width) // 2
  y_offset = (canvas_size - height) // 2

  black_canvas[y_offset:y_offset + height, x_offset:x_offset + width] = img

  return black_canvas

def segment_roi_from_image(meta_data: ImageMetaData) -> cv.Mat :
    dims = meta_data.get_image_dims()
    img = resize_image(meta_data.get_image())

    meta_data.annotations.sort(key = lambda data: data.type)
    annotation = meta_data.annotations[-1]

    annotation = [[pt[0]/dims[0], pt[1]/dims[1]] for pt in annotation.segmentMask]
    mask = create_binary_segmentation_mask(img, annotation, np.zeros_like(img))

    grey_mask = cv.cvtColor(mask, cv.COLOR_BGR2GRAY)
    _, binary_mask = cv.threshold(grey_mask, 1, 255, cv.THRESH_BINARY)

    segmented_image = cv.bitwise_and(img, img, mask=binary_mask)
    segmented_image = place_image_on_black_canvas(segmented_image)

    return segmented_image