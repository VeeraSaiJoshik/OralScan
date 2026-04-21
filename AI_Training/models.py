from enum import Enum
import cv2 as cv
import json

basePath = "./"

class segmentationType(Enum):
  LESION = 1
  CAVITY = 2

class Segmentation:
  def __init__(
      self,
      raw,
      bbox: list[int],
      segmentationMask,
      area: int,
      isCrowd: bool,
      type: segmentationType
  ) -> None:
    self.raw = raw
    self.bbox: list[int] = bbox
    self.segmentMask = segmentationMask
    self.area: int = area
    self.isCrowd: bool = isCrowd
    self.type: segmentationType = type

class ImageMetaData:
  def __init__(self, image: str, imageCategory: str, clinicalDiagnosis: str) -> None:
    # This is the name of the image in the images folder
    self.image: str = image
    self.id = 0
    # This is the category that the image belongs to : OPMD, Benign, Healthy, OCA
    self.imageCategory: str = imageCategory
    # This is the sepcific OPMD diagnosis that is assigned
    self.clinicalDiagnosis: str = clinicalDiagnosis.replace(
        "/ ", "->").replace("/", "->").replace("+ ", "_and_")
    # Annotations
    self.annotations: list[Segmentation] = []

  def get_image(self) :
    img = cv.imread(basePath + "Raw Data/Images/" + self.image + ".jpg")
    #if img == None : 
    #  img = cv.imread(basePath + "detection_dataset/images/train/" + self.image)
    #print("nurr")
    return img

  def get_image_dims(self) -> list[int]:
    height, width, _ = self.get_image().shape

    return [width, height]

class Architecture :
  def __init__(self, conv_layers: int, feature_dims: int):
    self.conv_layers = conv_layers
    self.features_dims = feature_dims