from data_parsing import parseAnnotationData, parseImageWiseData, retrieve_formatted_np_images
from data_splitting import split_train_val_test
from image_processor import place_image_on_black_canvas_binary, resize_image, normalize_segmentation_points, create_binary_segmentation_mask, place_image_on_black_canvas, imshow
from models import ImageMetaData, basePath
import cv2 as cv
import numpy as np
import os
from tqdm import tqdm
import json
from matplotlib import pyplot as plt

def get_binary_segmentation_mask(img: ImageMetaData, match_id = 1, resize=True):
    raw_img = resize_image(img.get_image()) if resize else img.get_image()
    height, width, _ = raw_img.shape
    mask_img = np.zeros((height, width), dtype = np.uint8)

    masked_lesions = 0

    for annotation in img.annotations:
      if annotation.type == match_id :
        masked_lesions += 1
        normalized_points = normalize_segmentation_points(annotation.segmentMask, img.get_image_dims())
        mask_img = create_binary_segmentation_mask(raw_img, normalized_points, mask_img)

    return raw_img, mask_img

def store_binary_segmentation_masks(imgs: list[ImageMetaData]):
    img_count = 0
  
    for img in imgs :
        img_count += 1

        raw_img, mask_img = get_binary_segmentation_mask(img)

        os.system("clear")
        print(img_count)

        cv.imwrite(basePath + "/Oral-Segmentation/Image/" + img.image + ".jpg", place_image_on_black_canvas(raw_img))
        cv.imwrite(basePath + "/Oral-Segmentation/Mask/" + img.image + ".jpg", place_image_on_black_canvas(mask_img))
        np.save(basePath + "/Oral-Segmentation/Mask/" + img.image + ".npy", place_image_on_black_canvas(mask_img))

def store_binary_segmentation_masks_roi(imgs: list[ImageMetaData]):
    img_count = 0
    image_tensor = np.zeros((len(imgs), 512, 512, 3))
    mask_tensor = np.zeros((len(imgs), 512, 512))

    for img in tqdm(imgs) :
        raw_img, mask_img = get_binary_segmentation_mask(img)
        image_tensor[img_count] = place_image_on_black_canvas(raw_img)
        mask_tensor[img_count] = place_image_on_black_canvas_binary(mask_img)
        img_count += 1
    
    return image_tensor, mask_tensor

def store_binary_segmentation_masks_roi_train_val():
   train, test, _ = split_train_val_test(0.8, -1, 0.2)
   
   train_imgs, train_mask = store_binary_segmentation_masks_roi(train)
   test_imgs, test_mask = store_binary_segmentation_masks_roi(test)

   np.save("./Raw Data/ROI_Train_Imgs", train_imgs)
   np.save("./Raw Data/ROI_Test_Imgs", test_imgs)
   np.save("./Raw Data/ROI_Train_Masks", train_mask)
   np.save("./Raw Data/ROI_Test_Masks", test_mask)

def resize_images(images: list[ImageMetaData]):
  image_count = 0
  for image in images:
    image_count += 1
    print(image_count)

    resized_image = resize_image(image.get_image())
    for annotation in image.annotations:
      mask = annotation.segmentMask
      cv.polylines(
          resized_image,
          [mask],
          isClosed=True,
          color=(255, 0, 0),
          thickness=5
      )

    cv.imwrite(
      basePath + "/ResizedImages/" + image.image + ".jpg",
      resized_image
    )

def show_mask_img_pair(img, mask):
    imshow(img)
    print(img.shape)
    segmented_image = cv.bitwise_and(img, img, mask=mask.squeeze().astype(np.uint8))
    imshow(segmented_image)
    plt.imshow(mask)

    plt.axis('off')
    plt.show()

def getLesionOnlyAnnotations(annotationsData: list[ImageMetaData], output_dir: str):
    annotations_map = {}
    annotations_map["images"] = []
    annotations_map["annotations"] = []
    annotations_map["categories"] = [
        {
            "id": 1,
            "name": "Lesion",
            "supercategory": "object"
        }
    ]

    for img in annotationsData :
        file_name = img.image + ".jpg"
        id = img.id
        annotations_map["images"].append({
            "file_name": file_name, 
            "id": id
        })
    
    annotaiton_id = 1
    for img in annotationsData :
      for annotation in img.annotations : 
        if annotation.raw["category_id"] == 1 : 
            annotations_map["annotations"].append({
              "id": annotaiton_id, 
              "image_id": annotation.raw["image_id"], 
              "category_id": 1, 
              "bbox": annotation.raw["bbox"], 
              "segmentation": annotation.raw["segmentation"],
              "area": annotation.raw["area"], 
              "iscrowd": 0
            })
            
            annotaiton_id += 1
    
    formatted_json = json.dumps(annotations_map, indent=4)

    with open(output_dir, "w") as out : 
      out.write(formatted_json)

def lesionOnlyAnnotations():
    getLesionOnlyAnnotations(parseAnnotationData(parseImageWiseData()), "./Raw Data/lesion_only_annotation.json")

def create_train_val_split(train):
    train_list, test_list, val_list = split_train_val_test(train=train, val=-1, test=1-train)

    getLesionOnlyAnnotations(train_list, "./Raw Data/TrainingAnnotations.json")
    getLesionOnlyAnnotations(test_list, "./Raw Data/TestingAnnotations.json")

    print(len(os.listdir("./Raw Data/Images")))

    for img in tqdm(train_list) : 
        img_name = img.image + ".jpg"
        img = cv.imread("./Raw Data/Images/" + img_name)

        cv.imwrite("./Raw Data/Training/" + img_name, img)
        #os.remove("./Raw Data/Images/" + img_name)
    
    for img in tqdm(test_list) : 
        img_name = img.image + ".jpg"
        img = cv.imread("./Raw Data/Images/" + img_name)

        cv.imwrite("./Raw Data/Testing/" + img_name, img)
        #os.remove("./Raw Data/Images/" + img_name)

def add_dims_to_annotations():
   # Testing
    # with open("./Raw Data/TestingAnnotations.json") as file : 
    #   testing_data = json.load(file)
    
    # new_imgs = []
    # for img in tqdm:
    #    print("./Raw Data/Testing/" + img["file_name"])
    #    mat_img = cv.imread("./Raw Data/Testing/" + img["file_name"])
    #    height, width, _ = mat_img.shape

    #    cur_img = {
    #         "file_name" : img["file_name"],
    #         "id": img["id"],
    #         "width": int(width),
    #         "height": int(height),
    #    }

    #    new_imgs.append(cur_img)
    
    # testing_data["images"] = new_imgs

    # formatted_json = json.dumps(testing_data, indent=4)

    # with open("./Raw Data/TestingAnnotationsV2.json", "w") as out : 
    #   out.write(formatted_json)
   # Training
    with open("./Raw Data/TrainingAnnotations.json") as file : 
      training_data = json.load(file)
    
    new_imgs = []
    for img in tqdm(training_data["images"]):
       mat_img = cv.imread("./Raw Data/Training/" + img["file_name"])
       height, width, _ = mat_img.shape

       cur_img = {
            "file_name" : img["file_name"],
            "id": img["id"],
            "width": int(width),
            "height": int(height),
       }

       new_imgs.append(cur_img)
    
    training_data["images"] = new_imgs

    formatted_json = json.dumps(training_data, indent=4)

    with open("./Raw Data/TrainingAnnotationsV2.json", "w") as out : 
      out.write(formatted_json)

def even_more_formatting(path):
    with open(path) as file : 
        training_data = json.load(file)
    
    annotations = []

    for annotation in training_data["annotations"]:
        annotation["segmentation"] = [annotation["segmentation"]]
        annotations.append(annotation)
    
    training_data["annotations"] = annotations

    formatted_json = json.dumps(training_data, indent=4)

    with open(path, "w") as out : 
      out.write(formatted_json)

if __name__ == "__main__":
   #store_binary_segmentation_masks_roi_train_val()
   print("this is a test")