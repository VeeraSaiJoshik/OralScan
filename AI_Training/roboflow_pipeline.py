import os
import shutil
from tqdm import tqdm
import cv2
import numpy as np
from data_parsing import parseAnnotationDataRoboFlow, parseImageWiseDataRoboFlow
from data_splitting import split_train_val_test, parseAnnotationData, parseImageWiseData
from image_processor import place_image_on_black_canvas, resize_image, resize_image_tuple, segment_roi_from_image
from roi_data_preperation import reduce_image_complexity
import json

class pt:
    def __init__(self, x, y):
        self.x = x
        self.y = y
    def raw(self) : 
        return (int(self.x), int(self.y))
    def normalize(self, width, height):
        self.x = self.x/width
        self.y = self.y/height
    def expand(self, width, height):
        self.x = int(self.x * width)
        self.y = int(self.y * height)
    
    def shift_x(self, shift):
        self.x += shift
        if self.x > 512 : 
            self.x = 512
    def shift_y(self, shift):
        self.y += shift
        if self.y > 512 : 
            self.y = 512
    
    def clamp(self):
        if self.x > 512 : 
            self.x = 512
        elif self.x < 0 : 
            self.x = 0
        
        if self.y > 512 : 
            self.y = 512
        elif self.y < 0 : 
            self.y = 0
            
class bbox :
    def __init__(self, raw_points):
        x = raw_points[0]
        y = raw_points[1]
        self.width = raw_points[2]
        self.height = raw_points[3]

        self.top_left = pt(x, y)
        self.top_right = pt(x + self.width, y)
        self.bottom_left = pt(x, y + self.height)
        self.bottom_right = pt(x + self.width, y + self.height)
    
    def center(self):
        self.width = self.top_right.x - self.top_left.x
        self.height = self.bottom_right.y - self.top_right.y

        return (int(self.top_left.x + self.width/2), int(self.top_left.y + self.height//2))

    def area(self) : 
        return self.width * self.height
    
    def normalize(self, width, height):
        self.top_left.normalize(width, height)
        self.top_right.normalize(width, height)
        self.bottom_left.normalize(width, height)
        self.bottom_right.normalize(width, height)
    
    def expand(self, width, height):
        self.width = width
        self.height = height

        self.top_left.expand(self.width, self.height)
        self.top_right.expand(self.width, self.height)
        self.bottom_left.expand(self.width, self.height)
        self.bottom_right.expand(self.width, self.height)
    
    def shift_x(self, shift):
        self.top_left.shift_x(shift)
        self.top_right.shift_x(shift)
        self.bottom_left.shift_x(shift)
        self.bottom_right.shift_x(shift)
    
    def shift_y(self, shift):
        self.top_left.shift_y(shift)
        self.top_right.shift_y(shift)
        self.bottom_left.shift_y(shift)
        self.bottom_right.shift_y(shift)
    
    def clamp(self):
        self.top_left.clamp()
        self.top_right.clamp()
        self.bottom_right.clamp()
        self.bottom_left.clamp()
    
    def print(self):
        print("=============BBOX============")
        print("| Top left     | " + str(self.top_left.raw()) + " " * (len(str(self.top_left.raw())) - 11) + "|") # 11 spaces
        print("| Bottom left  | " + str(self.bottom_left.raw()) + " " * (len(str(self.bottom_left.raw())) - 11) + "|") # 11 spaces
        print("| Bottom Right | " + str(self.bottom_right.raw()) + " " * (len(str(self.bottom_right.raw())) - 11) +  "|") # 11 spaces
        print("| Top Right    | " + str(self.top_right.raw()) + " " * (len(str(self.top_right.raw())) - 11) + "|") # 11 spaces
        print("=============================")




def within_bounds(cavity_bbox: bbox, lesion_bbox: bbox):
    return (cavity_bbox.top_left.x <= lesion_bbox.top_left.x) and (cavity_bbox.top_right.x >= lesion_bbox.top_right.x) and (cavity_bbox.top_left.y  <= lesion_bbox.top_left.y) and (cavity_bbox.bottom_left.y >= lesion_bbox.bottom_left.y)

def remove_duplicates():
    images = sorted(os.listdir("Raw Data/DetectionDatasetRaw/train"))
    cleaned_images = []

    for image in images : 
        if (image.split(".rf")[0] in [img.split(".rf")[0] for img in cleaned_images]) == False : 
            cleaned_images.append(image)

    for image in tqdm(cleaned_images):
        shutil.move("Raw Data/DetectionDatasetRaw/train/" + image, "detection_dataset/images/train/" + image)

def start_filling_detection_dataset():
    for image in tqdm(os.listdir("Raw Data/DetectionDatasetRaw/test")):
        shutil.move("Raw Data/DetectionDatasetRaw/test/" + image, "detection_dataset/images/test/" + image)
    for image in tqdm(os.listdir("Raw Data/DetectionDatasetRaw/valid")):
        shutil.move("Raw Data/DetectionDatasetRaw/valid/" + image, "detection_dataset/images/val/" + image)

def start_filling_detection_dataset_v2():
    train, test, _ = split_train_val_test(0.8, -1, 0.2)
    for img in tqdm(train) : 
        cv_img = img.get_image()
        cv2.imwrite("detection_dataset/images/train/" + img.image + ".jpg", cv_img)
    for img in tqdm(test) : 
        cv_img = img.get_image()
        cv2.imwrite("detection_dataset/images/val/" + img.image + ".jpg", cv_img)

def reduce_image_batch_complexity():
    images = parseAnnotationData(parseImageWiseData())
    train_list = os.listdir("detection_dataset/images/train/")
    val_list = os.listdir("detection_dataset/images/val/")
    
    for image in tqdm(images) : 
        new_image, _ = reduce_image_complexity(image)
        
        if image.image + ".jpg" in train_list : 
            cv2.imwrite("detection_dataset/images/train/" + image.image + ".jpg", new_image)
        elif image.image + ".jpg" in val_list : 
            cv2.imwrite("detection_dataset/images/val/" + image.image + ".jpg", new_image)
        else : 
            print("FAILED")

def split_annotation_by_type(img): 
    lesions = []
    cavity = []
    for annotation in img.annotations : 
        if annotation.type == 1 : 
            lesions.append(annotation)
        else : 
            cavity.append(annotation)

    return cavity, lesions

def format_annotation_data_3000_stats():
    images = parseAnnotationData(parseImageWiseData())
    average_area = 0
    ttl = 0

    for image in images:
        cavity, lesions = split_annotation_by_type(image)
        if len(cavity) == 0 : 
            w, h = image.get_image_dims()
            cavity_bbox = bbox([0, 0, w, h]) 
        else : 
            cavity_bbox = bbox(cavity[0].bbox)

        for lesion in lesions : 
            lesion_bbox = bbox(lesion.bbox)
            if within_bounds(cavity_bbox, lesion_bbox) == False : 
                img = image.get_image()
                cv2.rectangle(img, cavity_bbox.top_left.raw(), cavity_bbox.bottom_right.raw(), (0, 255, 0), 5)
                cv2.rectangle(img, lesion_bbox.top_left.raw(), lesion_bbox.bottom_right.raw(), (255, 0, 0), 5)
                cv2.imshow(image.image, img)
                cv2.waitKey(-1)
                print(cavity[0].bbox, lesion.bbox)
                break

            average_area += lesion_bbox.area()/cavity_bbox.area()
            ttl += 1
    
    print(average_area / ttl)

def format_annotation_data_3000():
    images = parseAnnotationData(parseImageWiseData())
    train_list = os.listdir("detection_dataset/images/train/")
    val_list = os.listdir("detection_dataset/images/val/")

    for image in tqdm(images):
        base_path = "detection_dataset/labels/train/" if image.image + ".jpg" in train_list else "detection_dataset/labels/val/" if image.image + ".jpg" in val_list else ""
        if base_path != "" :
            image_annotaiton_output = ""

            cavity, lesions = split_annotation_by_type(image)
            if len(cavity) == 0 : 
                w, h = image.get_image_dims()
                cavity_bbox = bbox([0, 0, w, h]) 
            else : 
                cavity_bbox = bbox(cavity[0].bbox)

            for lesion in lesions : 
                lesion_bbox = bbox(lesion.bbox)
                img = image.get_image()
                
                top_left_x = 0 if (lesion_bbox.top_left.x - cavity_bbox.top_left.x < 0) else lesion_bbox.top_left.x - cavity_bbox.top_left.x
                top_left_y = 0 if (lesion_bbox.top_left.y - cavity_bbox.top_left.y < 0) else lesion_bbox.top_left.y - cavity_bbox.top_left.y
                bottom_right_x = cavity_bbox.top_right.x - cavity_bbox.top_left.x if (cavity_bbox.top_right.x < lesion_bbox.top_right.x) else lesion_bbox.top_right.x - cavity_bbox.top_left.x
                bottom_right_y = cavity_bbox.top_right.y - cavity_bbox.bottom_right.y if(cavity_bbox.top_right.x < lesion_bbox.top_right.y) else lesion_bbox.bottom_right.y - cavity_bbox.top_right.y

                cropped_bbox = bbox([
                    top_left_x, 
                    top_left_y, 
                    bottom_right_x - top_left_x, 
                    bottom_right_y - top_left_y
                ])

                new_height, new_width = resize_image_tuple(cavity_bbox.height, cavity_bbox.width)

                cropped_bbox.normalize(cavity_bbox.width, cavity_bbox.height)
                cropped_bbox.expand(new_width, new_height)

                if((512 - new_height) < (512 - new_width)):
                    shift = (512 - new_width)//2
                    cropped_bbox.shift_x(shift)
                else : 
                    shift = (512 - new_height)//2
                    cropped_bbox.shift_y(shift)

                center = cropped_bbox.center()
                output = str(center[0]/512) + " " + str(center[1]/512) + " " + str(cropped_bbox.width/512) + " " + str(cropped_bbox.height/512)

                image_annotaiton_output += "0 " + output + "\n"
            
            image_annotaiton_output = image_annotaiton_output[:-2]
            with open(base_path + image.image + '.txt', 'w') as file:
                file.write(image_annotaiton_output)

def remove_noise():
    images = parseAnnotationData(parseImageWiseData())
    train_list = os.listdir("detection_dataset/images/train/")
    val_list = os.listdir("detection_dataset/images/val/")

    count = 0

    for image in tqdm(images) : 
        cavity, lesions = split_annotation_by_type(image)
        if len(lesions) == 0 : 
            base_path = "detection_dataset/images/train/" if image.image + ".jpg" in train_list else "detection_dataset/images/val/"
            os.remove(base_path + image.image + ".jpg")
            count += 1
    print(count)

def resize_images(folder: str):
    images = os.listdir("detection_dataset/images/" + folder)
    for image in tqdm(images) : 
        if (".json" in image) == False : 
            img = cv2.imread("detection_dataset/images/" + folder + "/" + image)
            w, h, _ = img.shape
            if w != 512 or h != 512 : 
                resized_img = resize_image(img)
                cv2.imwrite("detection_dataset/images/" + folder + "/" + image, resized_img)

def add_roboflow_annotaitons(folder: str):
    img_id_map = {}

    with open('detection_dataset/images/' + folder + "/_annotations.coco.json", 'r') as file : 
       annotations = json.load(file)
    for img in annotations["images"]:
        img_id_map[img["file_name"]] = img["id"]
    
    images = os.listdir("detection_dataset/images/" + folder + "/")

    for img in tqdm(images) : 
        if img in img_id_map : 
            id = img_id_map[img]
            image_annotations = []
            for annotation in annotations["annotations"] : 
                if annotation["image_id"] == id : 
                    print(annotation)
                    bbox = [pt/640 for pt in annotation["bbox"]]
                    bbox_format = [
                        bbox[0] + bbox[2]/2, 
                        bbox[1] + bbox[3]/2, 
                        bbox[2], 
                        bbox[3]
                    ]
                    image_annotations.append(bbox_format)
            
            annotations_content = "\n".join(["0 " + " ".join([str(i) for i in box]) for box in image_annotations])
            with open("detection_dataset/labels/" + folder + "/" + img.replace(".jpg", ".txt"), "w") as file :
                file.write(annotations_content)

def copy_roboflow_images(folder: str):
    path = "./detection_dataset/images/" + folder + "/"
    files = os.listdir(path)
    for file in tqdm(files) : 
        if ".rf." in file : 
            shutil.copy(path + file, "./Raw Data/no-aug-images/" + folder + "/" + file)

def remove_bad_data(images: list[int]):
    val = os.listdir("./detection_dataset/images/val/")
    train = os.listdir("./detection_dataset/images/train/")

    val_simplified = [name.split("_jpeg.rf.")[0] for name in val]
    train_simplified = [name.split("_jpeg.rf.")[0] for name in train]
    for image in tqdm(images) :
        if str(image) in val_simplified:
            file_name = val[val_simplified.index(image)]
            cv2.imshow("img", cv2.imread("./detection_dataset/images/val/" + file_name))
            os.remove("./detection_dataset/images/val/" + file_name)
            os.remove("./detection_dataset/labels/val/" + file_name.replace(".jpg", ".txt"))
        elif str(image) in train_simplified:
            file_name = train[train_simplified.index(image)]
            cv2.imshow("img", cv2.imread("./detection_dataset/images/train/" + file_name))
            os.remove("./detection_dataset/images/train/" + file_name)
            os.remove("./detection_dataset/labels/train/" + file_name.replace(".jpg", ".txt"))

def resistant_contour_in_bbox(image, lesion_bbox: bbox, canvas_size: int = 512,
                              min_area_ratio: float = 0.02,
                              approx_epsilon_ratio: float = 0.005):
    h, w = image.shape[:2]
    x0 = max(0, int(lesion_bbox.top_left.x))
    y0 = max(0, int(lesion_bbox.top_left.y))
    x1 = min(w, int(lesion_bbox.bottom_right.x))
    y1 = min(h, int(lesion_bbox.bottom_right.y))
    if x1 - x0 < 3 or y1 - y0 < 3:
        return None

    roi = image[y0:y1, x0:x1]
    if roi.ndim == 3:
        lab = cv2.cvtColor(roi, cv2.COLOR_BGR2LAB)
        l_channel = lab[:, :, 0]
    else:
        l_channel = roi

    clahe = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(8, 8))
    normalized = clahe.apply(l_channel)
    smoothed = cv2.bilateralFilter(normalized, d=7, sigmaColor=50, sigmaSpace=50)

    _, otsu = cv2.threshold(
        smoothed, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU
    )
    adaptive = cv2.adaptiveThreshold(
        smoothed, 255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY_INV,
        blockSize=max(11, ((min(otsu.shape) // 8) | 1)),
        C=4,
    )
    mask = cv2.bitwise_or(otsu, adaptive)

    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=1)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=2)

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    if not contours:
        return None

    roi_area = (x1 - x0) * (y1 - y0)
    contours = [c for c in contours if cv2.contourArea(c) >= roi_area * min_area_ratio]
    if not contours:
        return None

    cx_roi, cy_roi = (x1 - x0) / 2.0, (y1 - y0) / 2.0
    def score(c):
        area = cv2.contourArea(c)
        m = cv2.moments(c)
        if m["m00"] == 0:
            return -1
        cx = m["m10"] / m["m00"]; cy = m["m01"] / m["m00"]
        dist = ((cx - cx_roi) ** 2 + (cy - cy_roi) ** 2) ** 0.5
        return area / (1.0 + dist)
    contour = max(contours, key=score)

    epsilon = approx_epsilon_ratio * cv2.arcLength(contour, True)
    contour = cv2.approxPolyDP(contour, epsilon, True).reshape(-1, 2)
    if len(contour) < 3:
        return None

    contour = contour.astype(np.float32)
    contour[:, 0] = (contour[:, 0] + x0) / canvas_size
    contour[:, 1] = (contour[:, 1] + y0) / canvas_size
    contour = np.clip(contour, 0.0, 1.0)
    return contour


def refactor_roboflow_annotations(folder: str):
    images = parseAnnotationDataRoboFlow(parseImageWiseDataRoboFlow(folder))
    for image in tqdm(images) :
        semgented_image = segment_roi_from_image(image)

        x, y, width, height = image.annotations[0].bbox
        x = int(x)
        y = int(y)
        width = int(width)
        height = int(height)

        cropped_image = place_image_on_black_canvas(
            resize_image(
                semgented_image[y: y + height, x: x + width]
            )
        )

        cavity_bbox = bbox([int(x) for x in image.annotations[0].bbox])
        image_annotaiton_output = ""
        lesions: list[bbox] = []

        with open("./detection_dataset/labels/" + folder + "/" + image.image.replace(".jpg", ".txt"), mode = 'r') as file :
            for line in file :
                raw_coords = [float(n) for n in line.split(" ")[1:5]]
                raw_coords[0] = raw_coords[0] - raw_coords[2]/2
                raw_coords[1] = raw_coords[1] - raw_coords[3]/2
                lesions.append(bbox(raw_coords))

        for lesion_bbox in lesions :
            lesion_bbox.expand(512, 512)

            top_left_x = 0 if (lesion_bbox.top_left.x - cavity_bbox.top_left.x < 0) else lesion_bbox.top_left.x - cavity_bbox.top_left.x
            top_left_y = 0 if (lesion_bbox.top_left.y - cavity_bbox.top_left.y < 0) else lesion_bbox.top_left.y - cavity_bbox.top_left.y

            bottom_right_x = cavity_bbox.top_right.x - cavity_bbox.top_left.x if (cavity_bbox.top_right.x < lesion_bbox.top_right.x) else lesion_bbox.top_right.x - cavity_bbox.top_left.x
            bottom_right_y = cavity_bbox.top_right.y - cavity_bbox.bottom_right.y if(cavity_bbox.top_right.x < lesion_bbox.top_right.y) else lesion_bbox.bottom_right.y - cavity_bbox.top_right.y

            cropped_bbox = bbox([
                top_left_x,
                top_left_y,
                bottom_right_x - top_left_x,
                bottom_right_y - top_left_y
            ])

            new_height, new_width = resize_image_tuple(cavity_bbox.height, cavity_bbox.width)

            cropped_bbox.normalize(cavity_bbox.width, cavity_bbox.height)
            cropped_bbox.expand(new_width, new_height)

            if((512 - new_height) < (512 - new_width)):
                shift = (512 - new_width)//2
                cropped_bbox.shift_x(shift)
            else :
                shift = (512 - new_height)//2
                cropped_bbox.shift_y(shift)

            cropped_bbox.clamp()

            polygon = resistant_contour_in_bbox(cropped_image, cropped_bbox)
            if polygon is None:
                center = cropped_bbox.center()
                cx = center[0] / 512; cy = center[1] / 512
                hw = (cropped_bbox.width / 512) / 2; hh = (cropped_bbox.height / 512) / 2
                polygon = np.array([
                    [cx - hw, cy - hh],
                    [cx + hw, cy - hh],
                    [cx + hw, cy + hh],
                    [cx - hw, cy + hh],
                ], dtype=np.float32)

            flat = " ".join(f"{v:.6f}" for v in polygon.reshape(-1).tolist())
            image_annotaiton_output += "0 " + flat + "\n"

        image_annotaiton_output = image_annotaiton_output.rstrip("\n")
        with open("./detection_dataset/labels/" + folder + "/" + image.image.replace(".jpg", '.txt'), 'w') as file:
            file.write(image_annotaiton_output)
        cv2.imwrite("./detection_dataset/images/" + folder + "/" + image.image, cropped_image)

def create_v2(og_path: str):
    values = os.listdir(og_path)
    for val in tqdm(values) : 
        if ".rf." not in val : 
            shutil.copy(
                og_path + "/" + val,
                og_path.replace("detection_dataset", "detection_datasetv2") + "/" + val
            )

def create_v2_dataset():
    create_v2("./detection_dataset/images/val")
    create_v2("./detection_dataset/images/test")
    create_v2("./detection_dataset/images/train")
    create_v2("./detection_dataset/labels/val")
    create_v2("./detection_dataset/labels/train")

create_v2_dataset()
