import cv2
import numpy as np
import urllib.request as urllib
from utils.augmentations import letterbox
from ZydusProductCodeMappings import *

def load_image(image_path,size=640,idx=None):
    # original_image = cv2.imread(image_path)  # BGR
    original_image = image_path.copy()
    assert original_image is not None, 'Image Not Found ' + image_path
    image = letterbox(original_image,new_shape=size,stride=32,auto=True)[0]
    # Convert
    # image = image[:, :, ::-1].transpose(2, 0, 1)  # BGR to RGB, BHWC to BCHW, (n, 3, h, w)
    image = image.transpose((2, 0, 1))[::-1]
    image = np.ascontiguousarray(image)
    return image,original_image


def urls_to_image(image_url):
    try:
        req = urllib.urlopen(image_url)
        arr = np.asarray(bytearray(req.read()), dtype=np.uint8)
        image = cv2.imdecode(arr, cv2.IMREAD_COLOR)
        return image
    except:
        print("url not found ?")
        return image_url
    

def GetZydusBrandCategory(detection):
    for key,value in ZydusBrandDictionary.items():
        if detection in key:
            return value

def GetZydusBrandCount(Product_list):
    Brand_dict_Self = {}
    Brand_dict_Competition = {}
    AllBrand = {}
    for Product in Product_list:
        Brand = Product["Brand"]
        Count = Product["Count"]
        if Brand == '':
            continue
        target_dict = Brand_dict_Self if Product["Name"] in ZydusSelfProductList else Brand_dict_Competition
        if Brand not in AllBrand:
            AllBrand[Brand] = 0
        AllBrand[Brand] += Count
        if Brand not in target_dict:
            target_dict[Brand] = 0
        target_dict[Brand] += Count

    return AllBrand, Brand_dict_Self, Brand_dict_Competition