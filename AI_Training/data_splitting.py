from data_parsing import parseAnnotationData, parseImageWiseData
from models import ImageMetaData
import random
import math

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