from models import ImageMetaData, basePath, Segmentation
import cv2 as cv
import numpy as np
import csv
import json
from random import randint

def retrieve_formatted_np_images(image_list: list[ImageMetaData]):
  images_tensor = np.zeros((len(image_list), 512, 512, 3), dtype=np.uint8)
  mask_tensor = np.zeros((len(image_list), 512, 512, 1), dtype=np.bool_)

  image_number = 0
  for image in image_list:
    print(image_number)
    img = cv.imread(basePath + "/Oral-Segmentation/Image/" + image.image + ".jpg")

    mask_img = np.load(basePath + "/Oral-Segmentation/Mask/" + image.image + ".npy")
    mask_img = np.expand_dims(mask_img, axis=-1)

    images_tensor[image_number] = img
    mask_tensor[image_number] = mask_img.squeeze(-1)[:, :, 0:1]

    image_number += 1

  return (images_tensor, mask_tensor)

def retrieve_train_test_val_np_images(train, test, val):
  return retrieve_formatted_np_images(train), retrieve_formatted_np_images(test), retrieve_formatted_np_images(val)

def parseImageWiseData() -> list[ImageMetaData]:
  # Parse Imagewise Data
  image_wise_data: list[ImageMetaData] = []
  with open(basePath + '/Raw Data/Imagewise_Data.csv', mode='r')as file:
    csv_file = csv.reader(file)
    for data in csv_file:
      if (data[0] == "Image Name"):
        continue

      image_wise_data.append(ImageMetaData(
          image=data[0],
          imageCategory=data[1],
          clinicalDiagnosis=data[2],
      ))

  return image_wise_data

def parseImageWiseDataRoboFlow(folder: str) -> list[ImageMetaData]:
  # Parse Imagewise Data
  image_wise_data: list[ImageMetaData] = []
  with open(basePath + 'detection_dataset/images/' + folder + '/roboflow_data.json', mode='r') as file:
    json_data = json.load(file)

    for data in json_data["images"]:
      image_wise_data.append(ImageMetaData(
          image=data["file_name"],
          imageCategory=0,
          clinicalDiagnosis="",
      ))

  return image_wise_data

def parseAnnotationDataRoboFlow(image_wise_data: list[ImageMetaData]):
  # Parse Annotation Data
  annotationData = {}
  id2img = {}

  with open(basePath + 'detection_dataset/images/train/roboflow_data.json', mode='r') as file:
    annotationData = json.load(file)
    for image in annotationData["images"]:
      id2img[image["id"]] = image["file_name"]

    for image_map in annotationData["images"]:
      for image in image_wise_data:
        if image.image == id2img[image_map["id"]]:
          image.id = image_map["id"]
          break

    for annotation in annotationData["annotations"]:
      maskPoints = annotation["segmentation"]

      segmentationData = Segmentation(
        raw=annotation,
        area=annotation["area"],
        bbox=annotation["bbox"],
        isCrowd=annotation["iscrowd"] == 1,
        segmentationMask=np.array(maskPoints[0]).reshape((-1, 2)),
        type=2
      )

      for image in image_wise_data:
        if image.image == id2img[annotation["image_id"]]:
          image.annotations.append(segmentationData)
          break

  return image_wise_data

def parseAnnotationData(image_wise_data: list[ImageMetaData]):
  # Parse Annotation Data
  annotationData = {}
  id2img = {}

  with open(basePath + 'Raw Data/Annotation.json', mode='r') as file:
    annotationData = json.load(file)
    for image in annotationData["images"]:
      id2img[image["id"]] = image["file_name"].replace(".jpg", "")

    for image_map in annotationData["images"]:
      for image in image_wise_data:
        if image.image == id2img[image_map["id"]]:
          image.id = image_map["id"]
          break

    for annotation in annotationData["annotations"]:
      maskPoints = annotation["segmentation"]

      segmentationData = Segmentation(
        raw=annotation,
        area=annotation["area"],
        bbox=annotation["bbox"],
        isCrowd=annotation["iscrowd"] == 1,
        segmentationMask=np.array(maskPoints).reshape((-1, 2)),
        type=annotation["category_id"]
      )

      for image in image_wise_data:
        if image.image == id2img[annotation["image_id"]]:
          image.annotations.append(segmentationData)
          break

  return image_wise_data

def csv_to_map(filename):
    data_map = {}
    
    with open(filename, newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        
        # Initialize dictionary with empty lists for each column
        for column in reader.fieldnames:
            data_map[column] = []
        
        # Populate dictionary with column values
        for row in reader:
            for column in reader.fieldnames:
                data_map[column].append(row[column])
    
    return data_map

if __name__ == "__main__" : 
  data = parseImageWiseData()
  data = parseAnnotationData(data)
  
  for image_index in [ randint(0, len(data)) for i in range(10)] : 
    ting = data[image_index]
    
    polygon = np.array(ting.annotations[0].segmentMask, dtype=np.int32).reshape((-1, 2))
    image = ting.get_image()
   # Create a mask of the same size as the image
    mask = np.zeros(image.shape[:2], dtype=np.uint8)

    # Fill the polygon on the mask (hard mask)
    cv.fillPoly(mask, [polygon], 255)

    # Create a blurred (soft) version of the mask
    blurred_mask = cv.GaussianBlur(mask, (21, 21), 10)  # Adjust kernel size for more blur

    # Normalize the mask to keep transparency effect
    blurred_mask = blurred_mask.astype(float) / 255.0

    # Expand dimensions to match image channels
    blurred_mask = np.stack([blurred_mask] * 3, axis=-1)

    # Apply the mask to the image
    segmented = (image * blurred_mask).astype(np.uint8)

    # Show the result
    cv.imshow("Segmented Image with Soft Edges", image)
    cv.imshow("Segmented Image  Soft Edges", segmented)
    cv.waitKey(-1)
