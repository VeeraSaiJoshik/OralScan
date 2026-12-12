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

def crop_black_padding(img: cv2.Mat) -> cv2.Mat:
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    _, thresh = cv2.threshold(gray, 1, 255, cv2.THRESH_BINARY)
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    if not contours:
        return img

    x, y, w, h = cv2.boundingRect(max(contours, key=cv2.contourArea))
    return img[y:y+h, x:x+w]


def get_binary_segmentation_mask(formatted_img: cv2.Mat) -> tuple[cv2.Mat, cv2.Mat] | tuple[None, None]:
    np_matrix = np.expand_dims(formatted_img, axis=0)

    # Load model
    model_weights = "./roi_segmentation.h5"
    model = k.models.load_model(model_weights, compile=False)

    # Predict mask
    prediction = model.predict(np_matrix)
    prediction = np.argmax(prediction, axis=3)[0, :]  # Shape: (512, 512)

    # Prepare binary mask
    binary_mask = np.uint8(prediction == 1) * 255

    # Smooth edges using morphological operations
    kernel = np.ones((5, 5), np.uint8)
    smoothed_mask = cv2.morphologyEx(binary_mask, cv2.MORPH_OPEN, kernel)
    smoothed_mask = cv2.GaussianBlur(smoothed_mask, (5, 5), 0)

    contours, _ = cv2.findContours(smoothed_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    if not contours:
        print("No lesion area detected.")
        return None, None

    # Find the largest contour
    largest_contour = max(contours, key=cv2.contourArea)
    area = cv2.contourArea(largest_contour)
    total_area = formatted_img.shape[0] * formatted_img.shape[1]

    # Check for oversaturation
    if area > 0.4 * total_area:
        print("Oversaturated or invalid lesion.")
        return None, None

    # 1️⃣ Create transparent RGBA image (cropped)
    rgba_image = cv2.cvtColor(formatted_img, cv2.COLOR_BGR2BGRA)
    rgba_image[:, :, 3] = smoothed_mask

    x, y, w, h = cv2.boundingRect(largest_contour)
    cropped_rgba = rgba_image[y:y+h, x:x+w]

    # 2️⃣ Create overlay with transparent blue fill
    mask = np.zeros_like(formatted_img, dtype=np.uint8)
    cv2.drawContours(mask, [largest_contour], -1, (255, 255, 255), thickness=cv2.FILLED)

    # Blue mask only where contour is drawn
    blue_mask = np.zeros_like(formatted_img, dtype=np.uint8)
    blue_mask[mask[:, :, 0] > 0] = (248, 139, 0)  # BGR

    # Blend the blue mask with original image
    alpha = 0.5
    highlighted_img = cv2.addWeighted(formatted_img, 1.0, blue_mask, alpha, 0)

    return cropped_rgba, crop_black_padding(highlighted_img)



def get_cancer_classification(img): 
  return []

def main(img): 
  formatted_img = format_image(img)
  segmented_lesion = get_binary_segmentation_mask(formatted_img=formatted_img)

  return segmented_lesion

if __name__ == "__main__" : 
  path = "./test5.png"
  raw_img = cv2.imread(path)
  segmented_lesion, _ = main(raw_img)
  print(segmented_lesion)
  lesions = get_cancer_classification(segmented_lesion)
  cv2.imwrite("test.png", segmented_lesion)

  print("detect cancerous lesions : ", lesions)