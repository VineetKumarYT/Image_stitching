# import numpy as np
# import time
# from functools import wraps

# def measure_time(func):
#     @wraps(func)
#     def wrapper(*args, **kwargs):
#         start = time.perf_counter()     # Start time
#         result = func(*args, **kwargs)  # Run the function
#         end = time.perf_counter()       # End time
#         print(f"{func.__name__} took {end - start:.6f} seconds")
#         return result
#     return wrapper

# class Concat:

#     def concat_images_horizontally(self,images):
#         (image_A,image_B) = images
#         # image_B = Concat.horizontal_left_crop(image_B)

#         h1, w1 = image_A.shape[:2]
#         h2, w2 = image_B.shape[:2]

#         result_image = np.zeros((max(h1, h2), w1+w2,3), dtype=np.uint8)
#         result_image[:,:] = (0,0,0)

#         result_image[:h1, :w1,:3] = image_A
#         result_image[:h2, w1:w1+w2,:3] = image_B
        
#         return result_image    
        
#     def concat_images_vertically(self,images):
        
#         (image_A,image_B) = images
#         # image_B = Concat.vertical_top_crop(self,image_B)

#         h1, w1 = image_A.shape[:2]
#         h2, w2 = image_B.shape[:2]

#         result_image = np.zeros((h1+h2, max(w1,w2),3), dtype=np.uint8)
#         result_image[:,:] = (0,0,0)

#         result_image[:h1, :w1,:3] = image_A
#         result_image[h1:h1+h2, :w2,:3] = image_B
        
#         return result_image
        
#     def horizontal_left_crop(self,image):
#         # Load the image
#         img = image
#         # Calculate the desired size of the cropped image
#         width, height = img.shape[1], img.shape[0]
#         cropped_width = int(width * 0.3)

#         # Crop the image by taking a slice from the original image
#         cropped_img = img[:height, cropped_width:width]

#         # Save the cropped image
#         # cv2.imwrite("cropped_image.jpg", cropped_img)
#         return cropped_img
        
        
#     def vertical_top_crop(self,image):

#         img = image

#         # Calculate the height and width of the image
#         h, w = img.shape[:2]

#         # Calculate the desired height of the cropped image (20% of the original height)
#         new_h = int(h * 0.3)

#         # Crop the image by specifying the top-left corner and bottom-right corner of the crop box
#         cropped_img = img[new_h:h, :w]

#         # Save the cropped image
#         # cv2.imwrite("output.jpg", cropped_img)
#         return cropped_img

# import numpy as np
# import cv2
# import time
# from functools import wraps


# def measuretime(func):
#     @wraps(func)
#     def wrapper(*args, **kwargs):
#         start = time.perfcounter()  # Start time
#         result = func(*args, **kwargs)  # Run the function
#         end = time.perfcounter()  # End time
#         print(f"{func.__name__} took {end - start:.6f} seconds")
#         return result
#     return wrapper


# class Concat:
#     def concatimageshorizontally(self, images):
#         """
#         Simple horizontal concat:
#         - Dono images ko same height pe resize karta hai
#         - Side‑by‑side paste karta hai
#         """
#         imageA, imageB = images

#         # Validate inputs
#         if imageA is None or imageB is None:
#             raise ValueError("One or both images are None in concatimageshorizontally")

#         # Original sizes
#         h1, w1 = imageA.shape[:2]
#         h2, w2 = imageB.shape[:2]

#         # Target height = max of both
#         target_h = max(h1, h2)

#         # Resize both to same height
#         imageA = cv2.resize(imageA, (int(w1 * target_h / h1), target_h))
#         imageB = cv2.resize(imageB, (int(w2 * target_h / h2), target_h))

#         # Updated sizes
#         h1, w1 = imageA.shape[:2]
#         h2, w2 = imageB.shape[:2]

#         # Create result canvas (H x (W1+W2) x 3)
#         result = np.zeros((target_h, w1 + w2, 3), dtype=np.uint8)

#         # Paste first image on left
#         result[:h1, :w1] = imageA

#         # Paste second image on right
#         result[:h2, w1:w1 + w2] = imageB

#         return result

#     # Optional helper (agar kahin aur use karna ho)
#     def _simple_concat_horizontal(self, imageA, imageB):
#         return self.concatimageshorizontally([imageA, imageB])


import numpy as np
import cv2
import time
from functools import wraps


def measuretime(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perfcounter()
        result = func(*args, **kwargs)
        end = time.perfcounter()
        print(f"{func.__name__} took {end - start:.6f} seconds")
        return result
    return wrapper


class Concat:
    def concatimageshorizontally(self, images, overlap_px=30):
        """
        Horizontal stitching with small overlap + alpha blending.
        - Images ko same height pe resize karta hai
        - Beech me 'overlap_px' pixels blend karta hai
        """
        imageA, imageB = images

        if imageA is None or imageB is None:
            raise ValueError("One or both images are None in concatimageshorizontally")

        # 1) Same height
        h1, w1 = imageA.shape[:2]
        h2, w2 = imageB.shape[:2]
        target_h = max(h1, h2)

        imageA = cv2.resize(imageA, (int(w1 * target_h / h1), target_h))
        imageB = cv2.resize(imageB, (int(w2 * target_h / h2), target_h))

        h1, w1 = imageA.shape[:2]
        h2, w2 = imageB.shape[:2]

        # 2) Effective overlap (cannot be more than min width)
        overlap = min(overlap_px, w1, w2)

        # Result width = w1 + w2 - overlap
        result_w = w1 + w2 - overlap
        result = np.zeros((target_h, result_w, 3), dtype=np.uint8)

        # 3) Left part: imageA except its last 'overlap' columns
        result[:, :w1 - overlap] = imageA[:, :w1 - overlap]

        # 4) Right part: imageB except its first 'overlap' columns
        result[:, w1:] = imageB[:, overlap:]

        # 5) Overlap band: blend imageA right edge with imageB left edge
        bandA = imageA[:, w1 - overlap:w1].astype(np.float32)
        bandB = imageB[:, :overlap].astype(np.float32)

        # alpha: 1 -> 0 left to right for A, 0 -> 1 for B
        alpha = np.linspace(1.0, 0.0, overlap, dtype=np.float32)
        alpha = alpha.reshape(1, overlap, 1)  # broadcast to H x W x C

        blended = bandA * alpha + bandB * (1.0 - alpha)
        blended = blended.astype(np.uint8)

        result[:, w1 - overlap:w1] = blended

        return result
