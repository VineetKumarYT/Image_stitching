import time

import cv2
import uuid
import torch
import numpy as np
import pandas as pd
from ZydusProductCodeMappings import ZydusProductCodes, ZydusSelfProductList, ZydusCompetitionProductList, \
    ZydusBrandDictionary, yolov8
from ZydusUtilityCodes import load_image
from ultralytics.nn.tasks import attempt_load_weights
from ultralytics.utils import ops
# from ultralytics.utils.ops import xyxy2xywh
from utils.general import scale_boxes, non_max_suppression
from Zydusrotateandblurdetection.rotateandblurdetectyolov8 import rotatedandblurdetection
from models.experimental import attempt_load

YOLO_MODELS = {}


def ZydusProductDetectionByCode(weights, input_image, product_code, image_size=640, conf_thres=0.20, iou_thres=0.20):
    if product_code in ZydusProductCodes:
        products_names = ZydusProductCodes[product_code]
        st = time.perf_counter()  # Start time
        print(weights)
        # Load model and weights

        if weights[0] not in YOLO_MODELS:
            if product_code in yolov8:
                YOLO_MODELS[weights[0]] = attempt_load_weights(weights)  # load FP32 model
            else:
                YOLO_MODELS[weights[0]] = attempt_load(weights)
            # YOLO_MODELS[weights] = attempt_load(weights[0])

        model = YOLO_MODELS[weights[0]]
        end = time.perf_counter()  # Start time
        print("loading", end - st)
        names = model.module.names if hasattr(model, "module") else model.names  # Load all Yaml/txt File Names
        image, original_image = load_image(input_image, size=image_size, idx=None)
        image = torch.from_numpy(image)

        half = False
        image = image.half() if half else image.float()  # uint8 to fp16/32
        image = image / 255.0  # 0 - 255 to 0.0 - 1.0
        if len(image.shape) == 3:
            image = image[None]  # expand for batch dim
        # image = image[None] if len(image.shape) == 3 else image   # expand for batch dim
        if product_code in yolov8:
            preds = model(image, augment=False, visualize=False)
            preds = ops.non_max_suppression(preds, conf_thres=conf_thres, iou_thres=iou_thres, agnostic=False,
                                            max_det=1000, classes=None)
        else:
            preds = model(image, augment=False, visualize=False)[0]
            preds = non_max_suppression(preds, conf_thres, iou_thres, max_det=1000)

        for i, pred in enumerate(preds):
            s, original_img = "", original_image
            # p = Path(p)  # to Path
            s += "%gx%g " % image.shape[2:]  # print string Size of the image 
            gn = torch.tensor(original_img.shape)[[1, 0, 1, 0]]  # normalization gain whwh

            if len(pred) > 0:
                if product_code in yolov8:
                    pred[:, :4] = ops.scale_boxes(image.shape[2:], pred[:, :4], original_img.shape).round()
                else:
                    pred[:, :4] = scale_boxes(image.shape[2:], pred[:, :4], original_img.shape).round()

                sku_count = {}
                product_count = {}
                names_list = []
                for c in pred[:, -1].unique():
                    n = (pred[:, -1] == c).sum()  # detections per class
                    s += f"{n} {names[int(c)]}{'s' * (n > 1)}, "  # add to string
                    names_list.append(names[int(c)])

                    # Handing Exception
                    if not any(x in products_names for x in names_list):
                        product_count = {"No products detected according to given product code": 0}
                        totalproductcounts = 0

                    elif names[int(c)] in products_names:
                        sku_count = {names[int(c)]: int(n)}
                        if product_count == {"No products detected according to given product code": 0}:
                            product_count.clear()
                        product_count.update(sku_count)

                name_and_detection_cordinates = []
                for *xyxy, conf, cls in reversed(pred):
                    box = xyxy
                    c = int(cls)  # integer class
                    hide_labels = False
                    hide_conf = True
                    label = None if hide_labels else (names[c] if hide_conf else f"{names[c]} {conf:.2f}")
                    lw = None or round(0.002 * (original_image.shape[0] + original_image.shape[1]) / 1) + -1
                    p1, p2 = (int(box[0]), int(box[1])), (int(box[2]), int(box[3]))  # P = points
                    if label in products_names:
                        name_and_detection_cordinates.append((label, (p1[0], p1[1], p2[0], p2[1])))
                        color = (0, 0, 255) if label in ZydusSelfProductList else (
                            (255, 0, 0) if label in ZydusCompetitionProductList else (0, 0, 0))
                        cv2.rectangle(original_img, p1, p2, color, thickness=2, lineType=cv2.LINE_AA)
                        tf = max(lw - 20, 1)  # font thickness
                        w, h = cv2.getTextSize(label, 0, fontScale=lw / 20, thickness=tf)[0]  # text width, height
                        outside = p1[1] - h >= 3
                        p2 = p1[0] + w, p1[1] - h - 3 if outside else p1[1] + h + 3
                        cv2.rectangle(original_img, p1, p2, color, -1, cv2.LINE_AA)  # filled
                        cv2.putText(original_img, label, (p1[0], p1[1] - 2 if outside else p1[1] + h + 2), 0, lw / 20,
                                    color=(255, 255, 255), thickness=tf, lineType=cv2.LINE_AA)

                totalproductcounts = sum(list(product_count.values()))
            else:
                imagetype = rotatedandblurdetection(original_image)

                imagetype = imagetype.strip()
                if imagetype == "fair_images":
                    product_count = {"No products detected according to given product code": 0}
                    totalproductcounts = 0
                else:
                    product_count = {imagetype: 0}
                    totalproductcounts = 0
                    name_and_detection_cordinates = []

            return original_img, product_count, totalproductcounts
    else:
        product_count = {"ERROR-Please Enter Correct Product Code / Brand ID": 0}
        totalproductcounts = 0
        name_and_detection_cordinates = []
        return input_image, product_count, totalproductcounts

## ------------------------- Calling the Function ------------------------- #####

# Weights_1 = r"ZydusPackshot_V8L_5C_27June24_640B.pt"
# Weights_2 = r"ZYMTCTSUGARFREE.pt"

# # Weight_Path_1 = r"D:/YOLOV8_R&D/ZydusProductDetections/Model_Weights/ZydusPackshot_V8L_5C_27June24_640B.pt"
# # Weight_Path_1 = r"D:\RANJEET\YOLOV8\Zydus\ZydusProductDetections\Zydus_Model_Weights\ZydusNycil\ZydusPackshot_V8L_5C_27June24_640B.pt"

# # Weights = [Weights_1 , Weights_2]

# image = r"D:\DataPreparationAndCleaning\colin\img\Aerosols_1.jpg"
# # image = r"D:/YOLOV8_R&D/Images/Blur.png"
# image = cv2.imread(image)
# product_code = "ZYMTCTNYCIL"
# # ZydusCOLINyolov5

# original_image , product_count , totalproductcounts = ZydusProductDetectionByCode(Weights_2,image,product_code,image_size=640,conf_thres=0.20,iou_thres=0.20)

# print("Product_Count" , product_count)
# print("Total Product Counts" , totalproductcounts)
# # original_image = cv2.resize(original_image , (480,640))

# pic_id = str(uuid.uuid4())
# cv2.imwrite("flaskapp/imagepath/detected_"+pic_id+".png",original_image)  

# cv2.imshow("original_image",original_image)
# key = cv2.waitKey(0)
# if key == 27:                   #  Press ESC to destroy/close the image 
#     cv2.destroyAllWindows()
