from data_preperation import get_binary_segmentation_mask
from data_splitting import split_train_val_test
from models import ImageMetaData, Segmentation
from data_parsing import parseAnnotationData, parseImageWiseData
from image_processor import place_image_on_black_canvas, place_image_on_black_canvas_binary, resize_image
import cv2
from random import randint
import numpy as np
from tqdm import tqdm

def get_lesion_annotation(img: ImageMetaData) -> Segmentation:
    for segmentation in img.annotations : 
        if segmentation.type == 2 : 
            return segmentation

def crop_bbox(img, bbox):
    x, y, w, h = bbox
    return img[y : y + h, x : x + w]

def get_lesion_ratio(img):
    total_pixels = img.shape[0] * img.shape[1]  # height * width

    black_pixels = np.sum(np.all(img == [0, 0, 0], axis=-1))
    non_black_pixels = total_pixels - black_pixels
    
    return non_black_pixels / total_pixels

def reduce_image_complexity(img: ImageMetaData, dims = 512):
    image, mask = get_binary_segmentation_mask(img, match_id=1, resize=False)

    roi_data = get_lesion_annotation(img)
    _, mask_roi = get_binary_segmentation_mask(img, match_id=2, resize=False)
    mask_roi = mask_roi//255

    image_roi = cv2.bitwise_and(image, image, mask=mask_roi.astype(np.uint8))

    image_roi = crop_bbox(image_roi, roi_data.bbox) if roi_data != None else image_roi
    lesion_mask = crop_bbox(mask, roi_data.bbox) if roi_data != None else mask

    new_final_image = place_image_on_black_canvas(resize_image(image_roi, max_size=dims), canvas_size=dims)
    new_final_mask = place_image_on_black_canvas_binary(resize_image(lesion_mask, max_size=dims), canvas_size=dims)//255 * 255

    return new_final_image, new_final_mask

def reduce_images_complexity(imgs: list[ImageMetaData], image_dims = 512):
    img_tensor = np.zeros((len(imgs), image_dims, image_dims, 3))
    mask_tensor = np.zeros((len(imgs), image_dims, image_dims))

    for i in tqdm(range(len(imgs))):
        img = imgs[i]
        
        new_final_image, new_final_mask = reduce_image_complexity(img, dims=image_dims)

        img_tensor[i] = new_final_image
        mask_tensor[i] = new_final_mask
    
    return img_tensor, mask_tensor

def reduce_image_complexity_comp(img: ImageMetaData):
    image, mask = get_binary_segmentation_mask(img, match_id=1, resize=False)
    
    roi_data = get_lesion_annotation(img)
    _, mask_roi = get_binary_segmentation_mask(img, match_id=2, resize=False)
    mask_roi = mask_roi//255

    image_roi = cv2.bitwise_and(image, image, mask=mask_roi.astype(np.uint8))

    image_roi = crop_bbox(image_roi, roi_data.bbox) if roi_data != None else image_roi
    lesion_mask = crop_bbox(mask, roi_data.bbox) if roi_data != None else mask

    new_final_image = place_image_on_black_canvas(resize_image(image_roi))
    new_final_mask = place_image_on_black_canvas(resize_image(lesion_mask))//255 * 255

    og_final_image = place_image_on_black_canvas(resize_image(image))
    og_final_mask = place_image_on_black_canvas(resize_image(mask))//255 * 255

    return get_lesion_ratio(new_final_mask), get_lesion_ratio(og_final_mask), roi_data != None

def store_reduced_images(image_dims: int = 512):
    train, test, _ = split_train_val_test(0.8, -1, 0.2)
    
    train = list(filter(lambda image: len(image.annotations) > 1, train))
    test = list(filter(lambda image: len(image.annotations) > 1, test))

    img_tensor_train, mask_tensor_train = reduce_images_complexity(train, image_dims=image_dims)
    img_tensor_test, mask_tensor_test = reduce_images_complexity(test, image_dims=image_dims)

    np.save("./Raw Data/Reduced_Large_Train_Imgs.npy", img_tensor_train)
    np.save("./Raw Data/Reduced_Large_Test_Imgs.npy", img_tensor_test)
    np.save("./Raw Data/Reduced_Large_Train_Masks.npy", mask_tensor_train)
    np.save("./Raw Data/Reduced_Large_Test_Masks.npy", mask_tensor_test)

def get_ratio(images):
    new = og = 0
    success_trials = 0
    for image in tqdm(images):
        new_ratio, og_ratio, success =  reduce_image_complexity_comp(image)
        
        success_trials += 1 if success else 0
        new += new_ratio
        og += og_ratio

    print("og ratio", og/len(images))
    print("new ratio",  new/len(images))
    print("succesful trials", success)

if __name__ == "__main__":
    data = parseImageWiseData()
    data = parseAnnotationData(data)
    the = []
    for img in data : 
        if len(img.annotations) == 3 :
            the.append(img)

    img = the[10]
    
    segmented_img, _ = reduce_image_complexity(img)

    cv2.imshow("segment", img)