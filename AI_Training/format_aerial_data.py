import os
import cv2
import numpy as np

basePath = "/Volumes/Gunas/Oral_Cancer/test_data"

def rename_images():    
    folders = os.listdir(basePath)
    for folder in folders : 
        if "Tile" in folder : 
            for file in os.listdir(basePath + "/" + folder + "/images") : 
                image_path = basePath + "/" + folder + "/images/" + file
                image_path_new = basePath + "/" + folder + "/images/" + folder.replace(" ", "") + file
                
                os.rename(image_path, image_path_new)

def organize_images():
    folders = os.listdir(basePath)
    for folder in folders : 
        if "Tile" in folder : 
            for file in os.listdir(basePath + "/" + folder + "/images"):
                image_path = basePath + "/" + folder + "/images/" + file
                image_path_new = basePath + "/Images/" + file

                os.rename(image_path, image_path_new)
            
            for file in os.listdir(basePath + "/" + folder + "/masks"):
                mask_path = basePath + "/" + folder + "/masks/" + file
                mask_path_new = basePath + "/Masks/" + file

                os.rename(mask_path, mask_path_new)

def format_mask(mask):
    for row_i in range(len(mask)) : 
        for col_i in range(len(mask[row_i])) : 
            pix = mask[row_i][col_i]

            if pix[0] == 228 and pix[1] == 193 and pix[2] == 110 : 
                mask[row_i][col_i] = (255, 255, 255)
            else : 
                mask[row_i][col_i] = (0, 0, 0)
        
    return mask

def resize_mask_image_pars(img, mask): 
    og_dims = img.shape
    target_dims = ((int(img.shape[0]/512) + 1) * 512, (int(img.shape[1]/512) + 1) * 512, 3)

    new_mask = np.zeros(target_dims)
    new_img = np.zeros(target_dims, dtype=np.uint8)

    start_x = int((target_dims[0] - og_dims[0])/2)
    start_y = int((target_dims[1] - og_dims[1])/2)

    new_mask[start_x : start_x + og_dims[0], start_y : start_y + og_dims[1], :] = mask
    new_img[start_x : start_x + og_dims[0], start_y : start_y + og_dims[1], :] = img

    cv2.imshow("new mask", new_mask)
    cv2.imshow("new img", new_img)

    return new_img, new_mask

def crop_imgs(img, mask):
    height = img.shape[1]
    width = img.shape[0]

    tiles_img = []
    tiles_mask = []

    for y_mul in range(int(height/512)):
        for x_mul in range(int(width/512)):
            cropped_img = img[x_mul * 512 : x_mul * 512 + 512, y_mul * 512 : y_mul * 512 + 512]
            cropped_mask = mask[x_mul * 512 : x_mul * 512 + 512, y_mul * 512 : y_mul * 512 + 512]
            
            tiles_img.append(cropped_img)
            tiles_mask.append(cropped_mask)
    
    return tiles_img, tiles_mask

def format_mask_image_pairs(): 
    images = os.listdir(basePath + "/Images")
    masks = os.listdir(basePath + "/Masks")

    print(len(images), len(masks))

    final_imgs = []
    final_masks = []

    print(images, masks)

    for i in range(len(images)):
        img = images[i]
        mask = masks[i]

        print(img, mask)

        if (".DS_Store" in img + mask) == False :
            img = cv2.imread(basePath + "/Images/" + img)        
            mask = cv2.imread(basePath + "/Masks/" + mask)

            mask = format_mask(mask)

            img, mask = resize_mask_image_pars(img, mask)

            cropped_img_list, cropped_mask_list = crop_imgs(img, mask)
            
            print("cropping image")
            for img, mask in zip(cropped_img_list, cropped_mask_list):
                final_imgs.append(img)
                final_masks.append(mask)
        
    for i in range(len(final_imgs)):
        print(i)
        cv2.imwrite(basePath + "/Images_Cropped/" + str(i) + "_img.jpg", final_imgs[i])
        cv2.imwrite(basePath + "/Masks_Cropped/" + str(i) + "_img.jpg", final_masks[i])

def convert_to_tensor(imgs, masks):
    img_tensor = np.zeros((len(imgs), 512, 512, 3), dtype=np.uint8)
    mask_tensor = np.zeros((len(imgs), 512, 512), dtype=np.uint8)

    for i in range(len(imgs)):
        img = imgs[i]
        mask = masks[i]

        img = cv2.imread(basePath + "/Images_Cropped/" + img)
        mask = cv2.imread(basePath + "/Masks_Cropped/" + mask)
        mask = np.array([[255 if pix[0] > 100 else 0 for pix in row] for row in mask], dtype=np.uint8)

        img_tensor[i] = img
        mask_tensor[i] = mask
    
    return img_tensor, mask_tensor

def create_train_test_tensor():
    imgs = os.listdir(basePath + "/Images_Cropped")
    masks = os.listdir(basePath + "/Masks_Cropped")

    train_len = int(len(imgs) * 0.8)
    
    train_imgs = imgs[0: train_len]
    train_masks = masks[0: train_len]

    test_imgs = imgs[train_len:]
    test_masks = masks[train_len:]

    print("converting to tensor..")
    train_img_tensor, train_mask_tensor = convert_to_tensor(train_imgs, train_masks)
    test_img_tensor, test_mask_tensor = convert_to_tensor(test_imgs, test_masks)

    print("saving tensors...")
    np.save(basePath + '/Tensors/city_img_train.npy', train_img_tensor)
    np.save(basePath + '/Tensors/city_img_test.npy', test_img_tensor)
    np.save(basePath + '/Tensors/city_mask_train.npy', train_mask_tensor)
    np.save(basePath + '/Tensors/city_mask_test.npy', test_mask_tensor)

create_train_test_tensor()