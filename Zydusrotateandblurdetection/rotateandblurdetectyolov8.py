from ultralytics import YOLO
import cv2
weights = r"Zydusrotateandblurdetection/image_classification_yolov8l_6c_640B.pt"
def rotatedandblurdetection(image):
    model = YOLO(weights)
    results = model(image)

    for result in results:
        class_id = result.probs.top1
        name = result.names[class_id]
    return name

# image = cv2.imread("Merged_document.jpg")
# name = rotatedandblurdetection(image)
# print(name)