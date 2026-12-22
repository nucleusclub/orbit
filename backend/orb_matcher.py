import cv2
import numpy as np


def orb_match_images(uploaded_path, original_path):

    image1 = cv2.imread(str(uploaded_path), cv2.IMREAD_GRAYSCALE)
    image2 = cv2.imread(str(original_path), cv2.IMREAD_GRAYSCALE)

    if image1 is None or image2 is None:
        return {
            "matched": False,
            "good_matches": 0,
            "inliers": 0,
            "message": "Could not read images"
        }

    orb = cv2.ORB_create(nfeatures=3000)

    kp1, des1 = orb.detectAndCompute(image1, None)
    kp2, des2 = orb.detectAndCompute(image2, None)

    if des1 is None or des2 is None:
        return {
            "matched": False,
            "good_matches": 0,
            "inliers": 0,
            "message": "Not enough visual features"
        }

    matcher = cv2.BFMatcher(
        cv2.NORM_HAMMING,
        crossCheck=False
    )

    pairs = matcher.knnMatch(des1, des2, k=2)

    good = []

    for pair in pairs:
        if len(pair) == 2:
            first, second = pair

            if first.distance < 0.75 * second.distance:
                good.append(first)

    if len(good) < 8:
        return {
            "matched": False,
            "good_matches": len(good),
            "inliers": 0,
            "message": "Not enough matching features"
        }

    points1 = np.float32([
        kp1[m.queryIdx].pt for m in good
    ]).reshape(-1, 1, 2)

    points2 = np.float32([
        kp2[m.trainIdx].pt for m in good
    ]).reshape(-1, 1, 2)

    matrix, mask = cv2.findHomography(
        points1,
        points2,
        cv2.RANSAC,
        5.0
    )

    if matrix is None or mask is None:
        return {
            "matched": False,
            "good_matches": len(good),
            "inliers": 0,
            "message": "Geometric verification failed"
        }

    inliers = int(mask.ravel().sum())

    matched = (
        inliers >= 8
        and inliers / len(good) >= 0.30
    )

    return {
        "matched": matched,
        "good_matches": len(good),
        "inliers": inliers,
        "message": (
            "Geometric image match found"
            if matched
            else "No reliable geometric match"
        )
    }
