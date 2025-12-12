# import os
# import uuid, time

# import requests

# from Zydusconcatapp import Concat,measure_time
# from ZydusUtilityCodes import *
# from ZydusProductCodeMappings import *
# from ZydusWeights.ZydusModels import Zydusmultimodeldetection
# from flask import Flask,request,json,jsonify, send_from_directory


# app = Flask(__name__)
# # @app.route("/", methods = ["GET", "POST"])
# # def home():
# #     if request.method == "GET":
# #         payload = {
# #             "product_code":"ZYMTCTNYCIL",
# #             "image_url":"https://lisimagenewv2.loveinstore.com//LISImages/12_2024/LIS235/CategoryTrackingV2/8610_1733211917020.jpg"
# #                    }
# #         url = "http://127.0.0.1:5000/zydusproductdetectionbyproductcode"

# #         data =requests.post(url,params=payload)
# #         print(data.text)
# #         try:
# #             return jsonify({"data": data.json()})
# #         except ValueError:
# #             # Not JSON
# #             return jsonify({"data": data.text})

# def error_response(image):
#     list_of_products = [
#         {"Name": "404 - File or directory not found.", "Count": 0, "Brand": "", "Category": "", "ProductType": ""}]
#     # CompetitionBrandList = [{"Brand_Name" : "", "Brand_Facing" : 0, 'Category' : "",'Competition_Count': 0 , 'TotalCount': 0 }]
#     response = {"Product_Image_URL": image,
#                 "Products": list_of_products,
#                 "TotalCount": 0,
#                 "Self_Count": 0,
#                 "Competition_Count": 0,
#                 "Reason": "404 - File or directory not found.",
#                 "Brand": [],
#                 }
#     return jsonify(response)


# def load_image_smart(image_input):
#     """
#     Handles:
#     - Numpy image
#     - Local file path
#     - HTTP/HTTPS URL
#     - Returns None when invalid
#     """

#     # 1) Already a numpy image
#     if isinstance(image_input, np.ndarray):
#         return image_input

#     # 2) URL case
#     if isinstance(image_input, str) and image_input.startswith(("http://", "https://")):
#         try:
#             resp = requests.get(image_input, timeout=5)
#             resp.raise_for_status()

#             img_data = np.frombuffer(resp.content, np.uint8)
#             img = cv2.imdecode(img_data, cv2.IMREAD_COLOR)
#             return img
#         except Exception as e:
#             print("URL image load error:", e)
#             return None

#     # 3) Local file path
#     if isinstance(image_input, str):
#         img = cv2.imread(image_input)
#         if img is None:
#             print("File path load error:", image_input)
#         return img

#     # 4) Unsupported
#     print("Unsupported image type:", type(image_input))
#     return None
# @app.route("/")
# @measure_time
# def ZydusProductByProductCode():

#     image_url_path = "https://lisimagenewv2.loveinstore.com//LISImages/12_2024/LIS235/CategoryTrackingV2/8610_1733211917020.jpg"
                   
#     product_code = "ZYMTCTNYCIL"
#     if product_code not in ZydusProductCodes:
#         image = urls_to_image(image_url_path)
#         if type(image) == np.ndarray:
#             image_id = str(uuid.uuid4())
#             resultimagepath = str("/imagepath/detected_" + image_id + ".png")
#             cv2.imwrite("imagepath/detected_" + image_id + ".png", image)

#             return error_response(resultimagepath)
#         return error_response(image)

#     products_names = ZydusProductCodes[product_code]
#     # Unified smart loader
#     image = load_image_smart(image_url_path)

#     # If loading failed → return error
#     if image is None or not isinstance(image, np.ndarray):
#         return error_response("Failed to load image")

#     start = time.perf_counter()  # Start time

#     original_image , product_count , totalproductcounts = Zydusmultimodeldetection(image, product_code)

#     list_of_products = []
#     self_count = 0
#     competition_count = 0

#     #  Extracting Brand,Category and AI Codes
#     for key, value in product_count.items():
#         brandcategoryandAIcodes = GetZydusBrandCategory(key)
#         if key in ZydusSelfProductList:
#             self_count += value
#             ProductType = "Self"
#         elif key in ZydusCompetitionProductList:
#             competition_count += value
#             ProductType = "Competition"
#         else:
#             ProductType = ""
#         print("Detected Product Names==> ", key)

#         # Normalize brandcategoryandAIcodes into a list so indexing becomes safe
#         if brandcategoryandAIcodes is None:
#             info = ["", "", ""]
#         elif isinstance(brandcategoryandAIcodes, str):
#             info = [brandcategoryandAIcodes, "", ""]
#         else:
#             # ensure length 3 by padding shorter lists
#             info = list(brandcategoryandAIcodes) + ["", "", ""]
#             info = info[:3]

#         brand, category, ai_code = info[0], info[1], info[2]

#         list_of_products.append({
#             "Name": key,
#             "Count": value,
#             "Brand": brand,
#             "Category": category,
#             "AI SKU code": ai_code,
#             "ProductType": ProductType
#         })

#     end = time.perf_counter()  # Start time

#     print("list_of_products" , list_of_products,end-start)
#     start1 = time.perf_counter()  # Start time

#     AllBrand, self_brand , Competition_brand = GetZydusBrandCount(list_of_products)
#     end1 = time.perf_counter()  # Start time
#     print(f"{end1-start1:.6f} print brand cound time")
#     BrandList = []
#     SelfBrandList = []
#     CompetitionBrandList = []

#     if AllBrand:
#         for Brand, Count in AllBrand.items():
#             if brandcategoryandAIcodes is not None:
#                 brand_dict = {"Brand_Name": Brand,"Brand_Facing": Count,'Category': brandcategoryandAIcodes[1],'Self_Count': self_count,'Competition_Count': competition_count,'TotalCount': totalproductcounts}
#             else:
#                 brand_dict = {"Brand_Name": Brand,"Brand_Facing": Count,'Category': "",'Self_Count': self_count,'Competition_Count': competition_count,'TotalCount': totalproductcounts}

#             if Brand in SelfBrand:
#                 SelfBrandList.append(brand_dict)
#             else:
#                 CompetitionBrandList.append(brand_dict)
#             BrandList.append(brand_dict)

#     image_id = str(uuid.uuid4())
#     resultimagepath =str("/imagepath/detected_"+image_id+".png")
#     cv2.imwrite("imagepath/detected_"+image_id+".png",original_image)
#     response = {
#         "Product_Image_URL": resultimagepath,
#         "Products": list_of_products,
#         "TotalCount": totalproductcounts,
#         "Self_Count": self_count,
#         "Competition_Count": competition_count,
#         "Brand": BrandList
#     }

#     if key == "No products detected according to given product code":
#         response["Reason"] = "No products detected according to given product code"

#     return jsonify(response)



# Imagepath = 'imagepath'
# @app.route("/imagepath/<filename>")
# def return_image(filename):
#     return send_from_directory(Imagepath, filename)


# @app.route('/zydusmtgridwise', methods=['GET','POST'])
# def create_grid():
#     def url_to_img(url1):   # Function converts an URL to a readable image
#         req = urllib.urlopen(url1)  # Make sure to use urllib.request for Python 3
#         array = np.asarray(bytearray(req.read()), dtype=np.uint8)
#         img = cv2.imdecode(array, -1)
#         return img

#     start = time.time()
#     # Attempt to get JSON data if present
#     if request.json and 'grid' in request.json:
#         imagedata = request.json['grid']
#     elif request.method == 'GET':
#         imagedata = request.args.get('grid', None)
#         try:
#             imagedata = json.loads(imagedata)
#         except ValueError as e:
#             return jsonify({'error': 'Invalid JSON data'}), 400
#     else:
#         return jsonify({'error': 'Missing grid data'}), 400

#     num_rows = len(set(x["Row"] for x in imagedata))
#     num_cols = len(set(x["Column"] for x in imagedata))

#     image_urls = []
#     for row in range(num_rows):
#         for col in range(num_cols):
#             match = next((item for item in imagedata if item["Row"] == str(row) and item["Column"] == str(col)), None)
#             if match:
#                 image_urls.append(match["ImagePath"])
        
#     imagepathgridpositions = {}
#     chnks = (image_urls[i:i+num_cols]for i in range(0, len(image_urls), num_cols))

#     for ind, chnk in enumerate(chnks,1):
#         imagepathgridpositions["list_{}".format(ind)] = chnk  
        
#     concatverticalimageslist = []
#     image_list_column = []
#     panaroma = Concat()
#     if len(imagepathgridpositions.keys()) >=1 and num_cols >=1:
#         for key in imagepathgridpositions:
#             image_list_rowwise = []
#             for img_url in imagepathgridpositions[key]:
#                 img = url_to_img(img_url)        
#                 image_list_rowwise.append(img)
#             image_list = [image_list_rowwise[0]]   
#             print(len(image_list_rowwise))
#             for img in image_list_rowwise:
#                 cropped_result = panaroma.horizontal_left_crop(img)
#                 image_list.append(cropped_result)
#             print(">>>>>",len(image_list))
#             image_list.pop(1)
#             # print(image_list[0].shape,image_list[1].shape,image_list[2].shape,image_list[3].shape,image_list[4].shape) 
#             no_of_images = len(image_list)
#             print("No_of_images",no_of_images)
#             if no_of_images==2:
#                 # image_list[1] = panaroma.horizontal_left_crop(image_list[1])
#                 result = panaroma.concat_images_horizontally([image_list[0], image_list[1]])
#             elif no_of_images >2:
#                 # image_list[no_of_images-1] = panaroma.horizontal_left_crop(image_list[no_of_images-1])
#                 result = panaroma.concat_images_horizontally([image_list[no_of_images-2], image_list[no_of_images-1]])     
#                 for i in range(no_of_images - 2):
#                     # result = panaroma.horizontal_left_crop(result)
#                     result = panaroma.concat_images_horizontally([image_list[no_of_images-i-3],result])
#             else:
#                 result = image_list[0]
#             # pic_id = str(uuid.uuid4())
#             # cv2.imwrite("images_concat\stich_" + pic_id + ".png",result)
#             image_list_column.append(result)
#         concatverticalimageslist =[image_list_column[0]]
        
#         for img in image_list_column:
#             cropped_result = panaroma.vertical_top_crop(img)
#             concatverticalimageslist.append(cropped_result)
#         print("SSSSSSSSSSSS",len(concatverticalimageslist)) 
#         concatverticalimageslist.pop(1)      
#         if len(concatverticalimageslist)>1:
#             no_of_images = len(concatverticalimageslist)
#             if no_of_images==2:
#                 result = panaroma.concat_images_vertically([concatverticalimageslist[0], concatverticalimageslist[1]])
#             elif no_of_images >2:
#                 result = panaroma.concat_images_vertically([concatverticalimageslist[no_of_images-2], concatverticalimageslist[no_of_images-1]])
#                 for i in range(no_of_images - 2):
#                     result = panaroma.concat_images_vertically([concatverticalimageslist[no_of_images-i-3],result])
#             pic_id = str(uuid.uuid4())
#             resultimagepath =str("/imagepath/detected_"+pic_id+".jpg")
#             cv2.imwrite("imagepath/detected_" + pic_id + ".jpg",result)
#         else:
#             pic_id = str(uuid.uuid4())
#             resultimagepath =str("/imagepath/detected_"+pic_id+".jpg")
#             cv2.imwrite("imagepath/detected_" + pic_id + ".jpg",result)
#         end= time.time()
#         print(end-start)
#         return jsonify({"StitchedImagePath" : resultimagepath})
#     else:
#         pass

# # img_urls = "https://lisimagenewv2age-ur.loveinstore.com//LISImages/12_2024/LIS235/CategoryTrackingV2/8610_1733211917020.jpg"

# if __name__ == "__main__": 
#     app.run(port = 5000, debug = True)
    

# import os
# import uuid
# import time
# import requests
# import numpy as np
# import cv2
# from flask import Flask, request, jsonify, send_from_directory

# from Zydusconcatapp import Concat, measure_time
# from ZydusUtilityCodes import *
# from ZydusProductCodeMappings import *
# from ZydusWeights.ZydusModels import Zydusmultimodeldetection

# app = Flask(__name__)

# # Ensure imagepath folder exists
# Imagepath = 'imagepath'
# if not os.path.exists(Imagepath):
#     os.makedirs(Imagepath)

# def error_response(image):
#     list_of_products = [
#         {"Name": "404 - File or directory not found.", "Count": 0, "Brand": "", "Category": "", "ProductType": ""}]
#     response = {
#         "Product_Image_URL": image,
#         "Products": list_of_products,
#         "TotalCount": 0,
#         "Self_Count": 0,
#         "Competition_Count": 0,
#         "Reason": "404 - File or directory not found.",
#         "Brand": [],
#     }
#     return jsonify(response)

# def load_image_smart(image_input):
#     if isinstance(image_input, np.ndarray):
#         return image_input
#     if isinstance(image_input, str) and image_input.startswith(("http://", "https://")):
#         try:
#             resp = requests.get(image_input, timeout=5)
#             resp.raise_for_status()
#             img_data = np.frombuffer(resp.content, np.uint8)
#             img = cv2.imdecode(img_data, cv2.IMREAD_COLOR)
#             return img
#         except Exception as e:
#             print("URL image load error:", e)
#             return None
#     if isinstance(image_input, str):
#         img = cv2.imread(image_input)
#         if img is None:
#             print("File path load error:", image_input)
#         return img
#     print("Unsupported image type:", type(image_input))
#     return None

# @app.route("/")
# @measure_time
# def ZydusProductByProductCode():
#     image_url_path = "https://lisimagenewv2.loveinstore.com//LISImages/12_2024/LIS235/CategoryTrackingV2/8610_1733211917020.jpg"
#     product_code = "ZYMTCTNYCIL"

#     if product_code not in ZydusProductCodes:
#         image = load_image_smart(image_url_path)
#         if isinstance(image, np.ndarray):
#             image_id = str(uuid.uuid4())
#             save_path = os.path.join(Imagepath, f"detected_{image_id}.png")
#             cv2.imwrite(save_path, image)
#             resultimagepath = f"{request.host_url.rstrip('/')}/imagepath/detected_{image_id}.png"
#             return error_response(resultimagepath)
#         else:
#             return error_response("Failed to load image")

#     products_names = ZydusProductCodes[product_code]
#     image = load_image_smart(image_url_path)
#     if image is None or not isinstance(image, np.ndarray):
#         return error_response("Failed to load image")

#     start = time.perf_counter()
#     original_image, product_count, totalproductcounts = Zydusmultimodeldetection(image, product_code)

#     list_of_products = []
#     self_count = 0
#     competition_count = 0

#     for key, value in product_count.items():
#         brandcategoryandAIcodes = GetZydusBrandCategory(key)
#         if key in ZydusSelfProductList:
#             self_count += value
#             ProductType = "Self"
#         elif key in ZydusCompetitionProductList:
#             competition_count += value
#             ProductType = "Competition"
#         else:
#             ProductType = ""
#         if brandcategoryandAIcodes is None:
#             info = ["", "", ""]
#         elif isinstance(brandcategoryandAIcodes, str):
#             info = [brandcategoryandAIcodes, "", ""]
#         else:
#             info = list(brandcategoryandAIcodes) + ["", "", ""]
#             info = info[:3]
#         brand, category, ai_code = info[0], info[1], info[2]

#         list_of_products.append({
#             "Name": key,
#             "Count": value,
#             "Brand": brand,
#             "Category": category,
#             "AI SKU code": ai_code,
#             "ProductType": ProductType
#         })

#     AllBrand, SelfBrand, CompetitionBrand = GetZydusBrandCount(list_of_products)
#     BrandList = []
#     for Brand, Count in (AllBrand.items() if AllBrand else {}):
#         if brandcategoryandAIcodes is not None:
#             brand_dict = {
#                 "Brand_Name": Brand,
#                 "Brand_Facing": Count,
#                 'Category': brandcategoryandAIcodes[1],
#                 'Self_Count': self_count,
#                 'Competition_Count': competition_count,
#                 'TotalCount': totalproductcounts
#             }
#         else:
#             brand_dict = {
#                 "Brand_Name": Brand,
#                 "Brand_Facing": Count,
#                 'Category': "",
#                 'Self_Count': self_count,
#                 'Competition_Count': competition_count,
#                 'TotalCount': totalproductcounts
#             }
#         BrandList.append(brand_dict)

#     # Save image
#     image_id = str(uuid.uuid4())
#     save_path = os.path.join(Imagepath, f"detected_{image_id}.png")
#     cv2.imwrite(save_path, original_image)
#     resultimagepath = f"{request.host_url.rstrip('/')}/imagepath/detected_{image_id}.png"

#     response = {
#         "Product_Image_URL": resultimagepath,
#         "Products": list_of_products,
#         "TotalCount": totalproductcounts,
#         "Self_Count": self_count,
#         "Competition_Count": competition_count,
#         "Brand": BrandList
#     }

#     if key == "No products detected according to given product code":
#         response["Reason"] = "No products detected according to given product code"

#     return jsonify(response)

# @app.route("/imagepath/<filename>")
# def return_image(filename):
#     return send_from_directory(Imagepath, filename)

# if __name__ == "__main__":
#     app.run(port=5000, debug=True)





import os
import uuid
import time
import requests
import cv2
import numpy as np
from functools import wraps
from utils.stitch_images import stitch_two_images

from flask import Flask, request, json, jsonify, send_from_directory, session
from Zydusconcatapp import Concat, measuretime
from ZydusUtilityCodes import load_image
from ZydusProductCodeMappings import ZydusProductCodes
from ZydusWeights.ZydusModels import Zydusmultimodeldetection



# ============================================================================
# FLASK APP SETUP + LOGIN CONFIG
# ============================================================================

app = Flask(__name__)
app.secret_key = "zydus_detection_secret_key_123"  # Change this to a strong key in production

# Simple in-memory user credentials (use database in production)
VALID_USERS = {
    "admin": "admin123",
    "user": "user123",
    "zydus": "zydus_pass"
}


# ============================================================================
# LOGIN DECORATOR
# ============================================================================

def login_required(f):
    """Decorator to check if user is logged in via session"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'username' not in session:
            return jsonify({
                "error": "Not authenticated",
                "message": "Please login first at /login"
            }), 401
        return f(*args, **kwargs)
    return decorated_function


# ============================================================================
# LOGIN ROUTES
# ============================================================================

@app.route('/login', methods=['POST'])
def login():
    """
    User login endpoint

    Request JSON:
    {
        "username": "admin",
        "password": "admin123"
    }
    """
    try:
        data = request.get_json()

        if not data:
            return jsonify({"error": "No JSON data provided"}), 400

        username = data.get('username')
        password = data.get('password')

        # Validate input
        if not username or not password:
            return jsonify({
                "error": "Missing credentials",
                "message": "username and password are required"
            }), 400

        # Check credentials
        if username in VALID_USERS and VALID_USERS[username] == password:
            session['username'] = username
            return jsonify({
                "message": "Login successful",
                "username": username,
                "status": "authenticated"
            }), 200
        else:
            return jsonify({
                "error": "Invalid credentials",
                "message": "Username or password is incorrect"
            }), 401

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/logout', methods=['POST'])
def logout():
    """Logout endpoint - clears session"""
    try:
        session.pop('username', None)
        return jsonify({
            "message": "Logged out successfully",
            "status": "logged_out"
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/auth_status', methods=['GET'])
def auth_status():
    """Check current authentication status"""
    if 'username' in session:
        return jsonify({
            "authenticated": True,
            "username": session['username']
        }), 200
    else:
        return jsonify({
            "authenticated": False,
            "message": "Not logged in"
        }), 401


# ============================================================================
# HOME ROUTE
# ============================================================================

@app.route('/', methods=['GET', 'POST'])
def home():
    """Home endpoint - no login required"""
    if request.method == 'GET':
        return jsonify({"message": "Welcome to Zydus Detection API"}), 200
    return jsonify({"message": "POST not supported on /"}), 200


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def errorresponse(image_path, listofproducts):
    """Error response format"""
    response = {
        "ProductImageURL": image_path,
        "Products": listofproducts,
        "Name": "404 - File or directory not found.",
        "Count": 0,
        "Brand": [],
        "Category": [],
        "ProductType": []
    }
    return response



# ============================================================================
# DETECTION ROUTE (PROTECTED)
# ============================================================================

@app.route('/zydusproductdetectionbyproductcode', methods=['GET', 'POST'])
@login_required  # ← PROTECTED BY LOGIN
@measuretime
def ZydusProductByProductCode():
    """
    Product detection endpoint - requires authentication

    Query params:
    - productcode: e.g., "ZYMTCTNYCIL"
    - imageurl: image URL or local path
    """
    try:
        productcode = request.args.get('productcode', None)
        imageurlpath = request.args.get('imageurl', None)

        if productcode not in ZydusProductCodes:
            return errorresponse(imageurlpath, [])

        # Load image (from URL or local path)
        image, originalimage = load_image(imageurlpath, size=640, idx=None)


        if image is None or not isinstance(image, np.ndarray):
            return errorresponse(imageurlpath, [])

        # Run detection
        start = time.perfcounter()
        originalimage, productcount, totalproductcounts = Zydusmultimodeldetection(
            image, productcode
        )
        end = time.perfcounter()

        # Save detected image
        imageid = str(uuid.uuid4())
        resultimagepath = f"Imagepath/detected/{imageid}.png"
        cv2.imwrite(resultimagepath, originalimage)

        # Build response
        listofproducts = []
        for key, value in productcount.items():
            listofproducts.append({
                "Name": key,
                "Count": value,
                "ProductType": "Self"
            })

        response = {
            "ProductImageURL": resultimagepath,
            "Products": listofproducts,
            "TotalCount": totalproductcounts,
            "DetectionTime": f"{end - start:.2f}s"
        }

        return jsonify(response), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ============================================================================
# STITCHING ROUTE (PROTECTED)
# ============================================================================
@app.route('/zydusmtgridwise', methods=['POST'])
@login_required
def creategrid():
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No JSON data provided"}), 400

        left_path  = data.get("left")
        right_path = data.get("right")

        if not left_path or not right_path:
            return jsonify({"error": "left/right missing"}), 400

        def url_to_local(path_or_url, fname):
            if path_or_url.startswith("http://") or path_or_url.startswith("https://"):
                import urllib.request
                resp = urllib.request.urlopen(path_or_url)
                arr = np.asarray(bytearray(resp.read()), dtype=np.uint8)
                img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
                os.makedirs('Imagepath/detected', exist_ok=True)
                tmp_path = os.path.join("Imagepath", "detected", fname)
                cv2.imwrite(tmp_path, img)
                return tmp_path
            else:
                return path_or_url

        left_local  = url_to_local(left_path,  "tmp_left.jpg")
        right_local = url_to_local(right_path, "tmp_right.jpg")

        result = stitch_two_images(left_local, right_local, target_h=800, shift_y=85, overlap_px=0)
        if result is None:
            return jsonify({"error": "stitch failed"}), 500

        picid = str(uuid.uuid4())
        resultimagepath = f"Imagepath/detected/{picid}.jpg"
        cv2.imwrite(resultimagepath, result)

        return jsonify({
            "StitchedImagePath": resultimagepath,
            "Status": "Success",
            "ImagesStitched": 2
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ============================================================================
# IMAGE SERVE ROUTE
# ============================================================================

@app.route('/Imagepath/<path:subpath>', methods=['GET'])
def returnimage(subpath):
    """
    Serve images from Imagepath folder, including subfolders like detected/
    Example URL:
    /Imagepath/detected/<filename>.jpg
    """
    return send_from_directory('Imagepath', subpath)


# ============================================================================
# RUN APP
# ============================================================================

if __name__ == '__main__':
    # Create Imagepath directory if it doesn't exist
    os.makedirs('Imagepath/detected', exist_ok=True)
    app.run(port=5000, debug=True)

