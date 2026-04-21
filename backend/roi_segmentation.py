import cv2
import numpy as np
import tensorflow as tf
import keras as k

def resize_image(image, max_size=512):
  height, width = image.shape[:2]
  if width > height:
    scale = max_size / width
  else:
    scale = max_size / height

  new_width = int(width * scale)
  new_height = int(height * scale)
  resized_image = cv2.resize(image, (new_width, new_height), interpolation=cv2.INTER_AREA)

  return resized_image

def place_image_on_black_canvas(img, canvas_size = 512):
  height, width = img.shape[:2]
  if len(img.shape) == 2 :
    img = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)

  black_canvas = np.zeros((canvas_size, canvas_size, 3), dtype=np.uint8)

  x_offset = (canvas_size - width) // 2
  y_offset = (canvas_size - height) // 2

  black_canvas[y_offset:y_offset + height, x_offset:x_offset + width] = img

  return black_canvas

def format_image(raw_img: cv2.Mat) -> cv2.Mat : 
    resized_image: cv2.Mat = resize_image(raw_img)
    return place_image_on_black_canvas(resized_image)

def get_binary_segmentation_mask(formatted_img: cv2.Mat) -> cv2.Mat : 
  # convert the image into a formatted numpy image
  np_matrix = np.expand_dims(formatted_img, axis = 0)

  # load model
  model_weights = "./roi_segmentation.h5"
  model = k.models.load_model(model_weights, compile=False)
  
  # get output
  prediction = model.predict(np_matrix)
  prediction = np.argmax(prediction, axis = 3)[0, :, :]

  masked_image = np.zeros_like(formatted_img)  # Initialize as black (same shape as img[0])
  masked_image[prediction == 1] = formatted_img[prediction == 1]  # Adjust based on your mask value (1 in this case)

  print(prediction)

  cv2.imshow("img", masked_image)
  cv2.waitKey(-1)

def get_cancer_classification(img): 
  return []

if __name__ == "__main__" : 
  path = "./test4.png"
  raw_img = cv2.imread("./test5.png")
  formatted_img = format_image(raw_img)

  segmented_lesion = get_binary_segmentation_mask(formatted_img=formatted_img)
  lesions = get_cancer_classification(segmented_lesion)

  cv2.imwrite("./test.png",segmented_lesion)


  print("detect cancerous lesions : ", lesions)