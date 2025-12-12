import cv2
import numpy as np


def stitch_two_images(
    left_path,
    right_path,
    target_h=800,
    shift_y=85,
    overlap_px=0
):
    left  = cv2.imread(left_path)
    right = cv2.imread(right_path)

    if left is None or right is None:
        print("Error: image read failed")
        return None

    hL, wL = left.shape[:2]
    hR, wR = right.shape[:2]
    print("Original:", (hL, wL), (hR, wR))

    if abs(hL - hR) < 5 and abs(wL - wR) < 5:
        print("Same size -> direct scale")
        scale = target_h / max(hL, hR)
        left  = cv2.resize(left,  (int(wL*scale), target_h))
        right = cv2.resize(right, (int(wR*scale), target_h))
    else:
        print("Different size -> height match")
        left  = cv2.resize(left,  (int(wL*target_h/hL), target_h))
        right = cv2.resize(right, (int(wR*target_h/hR), target_h))

    hL, wL = left.shape[:2]
    hR, wR = right.shape[:2]
    print("Resized:", (hL, wL), (hR, wR))

    H = min(hL, hR)
    left  = left[:H, :]
    right = right[:H, :]

    extra_h = abs(shift_y)
    out_h = H + extra_h
    out_w = wL + wR - overlap_px  # future use

    left_big = cv2.copyMakeBorder(
        left, 0, extra_h, 0, 0, borderType=cv2.BORDER_REPLICATE
    )

    M = np.float32([[1, 0, 0], [0, 1, shift_y]])
    right_big = cv2.warpAffine(
        right, M, (wR, out_h), borderMode=cv2.BORDER_REPLICATE
    )

    if overlap_px > 0:
        overlap_px = min(overlap_px, min(wL, wR))
        print(f"Removing fixed overlap: {overlap_px}px")
        left_crop  = left_big[:, :wL-overlap_px]
        right_crop = right_big[:, overlap_px:]
    else:
        print("No overlap removal")
        left_crop  = left_big
        right_crop = right_big

    H_final = min(left_crop.shape[0], right_crop.shape[0])
    left_final  = left_crop[:H_final, :]
    right_final = right_crop[:H_final, :]

    stitched = np.hstack((left_final, right_final))
    print("Final:", stitched.shape)
    return stitched


# ---------- TEST ONLY (optional) ----------
if __name__ == "__main__":
    left_img  = "6120_1763093879122.jpg"
    right_img = "6120_1763093882225.jpg"

    result = stitch_two_images(
        left_img, right_img,
        target_h=800,
        shift_y=85,
        overlap_px=0
    )

    if result is not None:
        cv2.imwrite("stitched_safe.jpg", result)
        cv2.imshow("Stitched Image", result)
        cv2.waitKey(0)
        cv2.destroyAllWindows()
