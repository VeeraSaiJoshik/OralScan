import json
import os
import cv2
from format_detection_dataset import bbox
from random import randint

def sanity_check_annotations(json_path):
    """
    Perform a sanity check on the annotations in a COCO-style JSON file.
    
    Args:
    - json_path (str): Path to the COCO-style JSON annotation file.
    
    Returns:
    - dict: A summary of issues found during the check.
    """
    with open(json_path, 'r') as f:
        data = json.load(f)
    
    issues = {
        "invalid_segmentation": 0,
        "invalid_polygon": 0,
        "empty_segmentation": 0,
        "valid_annotations": 0
    }
    
    for annotation in data.get('annotations', []):
        segmentation = annotation.get('segmentation')
        
        if isinstance(segmentation, int):
            # Invalid segmentation (e.g., 0 or a single integer)
            issues["invalid_segmentation"] += 1
            print(f"Invalid segmentation (integer) in annotation id {annotation['id']} (image_id: {annotation['image_id']})")
        elif isinstance(segmentation, list):
            if len(segmentation) == 0:
                # Empty segmentation (valid polygon but no coordinates)
                issues["empty_segmentation"] += 1
                print(f"Empty segmentation in annotation id {annotation['id']} (image_id: {annotation['image_id']})")
            elif len(segmentation) % 2 != 0:
                # Invalid polygon (odd number of coordinates)
                issues["invalid_polygon"] += 1
                print(f"Invalid polygon (odd number of coordinates) in annotation id {annotation['id']} (image_id: {annotation['image_id']})")
            else:
                # Valid polygon format
                issues["valid_annotations"] += 1
        
        else:
            # Unrecognized segmentation format
            issues["invalid_segmentation"] += 1
            print(f"Unrecognized segmentation format in annotation id {annotation['id']} (image_id: {annotation['image_id']})")
    
    # Print summary
    print("\nSanity check completed.")
    print(f"Valid annotations: {issues['valid_annotations']}")
    print(f"Invalid segmentation (integer): {issues['invalid_segmentation']}")
    print(f"Invalid polygons (odd number of points): {issues['invalid_polygon']}")
    print(f"Empty segmentation: {issues['empty_segmentation']}")
    
    return issues

def get_3000_image_distribution(bucket: str):
    images = os.listdir("./detection_dataset/images/" + bucket + "/")
    selected_images = []

    for image in sorted(images) :
        if ".rf." not in image and ".json" not in image:
            #print(image, end = " | ")
            selected_images.append(image)
    
    return selected_images

def draw_image_mask_pair(file_name: str, folder: str):
    img = cv2.imread("./detection_dataset/images/" + folder + "/" + file_name + ".jpg")
    lesions = []
    with open("./detection_dataset/labels/" + folder + "/" + file_name + ".txt") as file : 
        for line in file.readlines(): 
            center_x, center_y, width, height = [float(n) * 512 for n in line.split(" ")[1:5]]

            lesions.append(
                bbox([ int(x) for x in [center_x - width//2, center_y - height//2, width, height]])
            )
    
    for lesion in lesions : 
        cv2.rectangle(img, lesion.top_left.raw(), lesion.bottom_right.raw(), (0, 255, 0), 5)
    
    cv2.imshow("sanity check", img)
    cv2.waitKey(-1)

def sanity_check_dataset():
    val_imgs = os.listdir("./detection_dataset/images/val/")
    train_imgs = os.listdir("./detection_dataset/images/train/")

    val_imgs_sample = [ val_imgs[randint(0, len(val_imgs))] for i in range(10)]
    train_imgs_sample = [ train_imgs[randint(0, len(train_imgs))] for i in range(10)]

    for img in val_imgs_sample : 
        draw_image_mask_pair(img.replace(".jpg", ""), "val")
    for img in train_imgs_sample : 
        draw_image_mask_pair(img.replace(".jpg", ""), "train")

sanity_check_dataset()