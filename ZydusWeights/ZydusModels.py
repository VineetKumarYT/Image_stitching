from ZydusProductDetection import ZydusProductDetectionByCode

# Example  =  {"ZydusAIRWICKFMR": ((["Weights_path"], Image_size , confidence_threshold , iou_threshold),)} 

weight_paths = {
                "ZYMTCTNYCIL":((["ZydusWeights/Nycil_V8X_25C_02DEC24_640B.pt"], 640 , 0.15 , 0.20),),
                "ZYMTCTSUGARFREE":((["ZydusWeights/Sugarfree_V8X_21C_05DEC24_640B.pt"], 640 , 0.10 , 0.10),),
                "ZYMTCTCOMPLAN" : ((["ZydusWeights/Complan_V8X_62C_13OCT24_640B.pt"], 640 , 0.10 , 0.10),),
                "ZYMTCTSUGARLITE" :((["ZydusWeights/SUGARLITE_V8L_03C_02AUGUST24_640B.pt"], 640, 0.25, 0.10),),
                "ZYMTCTGLUCOND":((["ZydusWeights/GluconD_V8L_28C_29OCT24_640B.pt"], 640 , 0.20 , 0.01),),
                "ZYMTGTCTEYPEELOFF":((["ZydusWeights/ZYMTGTCTEYPEELOFF_V8L_4C_14AUG_2024B.pt"], 640 , 0.10 , 0.10),),
                "ZYMTCTEYSCRUB":((["ZydusWeights/ZYMTCTEYSCRUB_V8L_8C_14AUG_2024_640B.pt"], 640 , 0.10 , 0.10),),
                "ZYMTCTNUTRALITEBUTTER":((["ZydusWeights/NUTRALITEBUTTER_V8X_10C_20AUG24_640B.pt"], 640 , 0.25 , 0.10),),
                "ZYMTCTEYBODYLOTION":((["ZydusWeights/EYBodyLotion_V8X_63C_28JAN25_640B.pt"], 640 , 0.25 , 0.10),),
                "ZYMTCTEYFACEWASH":((["ZydusWeights/EYFACEWASH_V8L_22C_08SEP24_640B.pt"], 640 , 0.25 , 0.10),),
                "ZYMTCTEYDTAN": ((["ZydusWeights/EYDTAN_V8L_02C_30AUGUST24_640B.pt"], 640 , 0.25 , 0.10),),
                "ZYMTCTNUTRALITEFATSPREAD": ((["ZydusWeights/ZYMTCTNUTRALITEFATSPREAD_V8X_04C_26DEC24_640B.pt"], 640 , 0.20 , 0.10),),
                "ZYMTCTNUTRALITEGHEE": ((["ZydusWeights/NUTRALITEGHEE_V8X_15C_11SEP24_640B.pt"], 640 , 0.25 , 0.10),),
                "ZYMTCTCHOCO":((["ZydusWeights/CHOCO_V8X_02C_21JAN25_640B.pt"], 640 , 0.25 , 0.10),),
                "ZYMTCTSFDELIGHT":((["ZydusWeights/sfdelite_V8X_07C_19FEB25_640B.pt"], 640 , 0.25 , 0.10),),

                }

# yolov8 = ['ZYMTCTNYCIL',  ]

def get_weights(product_code):
    model_weights = weight_paths.get(product_code)
    return model_weights

def Zydusmultimodeldetection(input_image, product_code):
    Models = get_weights(product_code)

    product_counts = {}
    not_detection ={}
    totalproductcounts = 0
    for weights, image_size, conf_thres, iou_thres in Models:
        original_img, product_count, totalcount = ZydusProductDetectionByCode(weights, input_image, product_code,image_size=image_size, conf_thres=conf_thres, iou_thres=iou_thres)
        if list(product_count.values())[0] == 0:
            not_detection = product_count
        else: 
            product_counts.update(product_count)

        input_image = original_img
        totalproductcounts += totalcount
    if product_counts:
        return original_img, product_counts, totalproductcounts
    else:
        return original_img, not_detection, totalproductcounts
