import cv2
import numpy as np
import matplotlib.pyplot as plt
import random

# Load images
query_img = cv2.imread('query.png', cv2.IMREAD_GRAYSCALE)  # Book cover
scene_img = cv2.imread('scene2.png', cv2.IMREAD_GRAYSCALE)  # Book in real-world setting

# Initialize ORB detector
orb = cv2.ORB_create()

# Detect keypoints and compute descriptors
keypoints1, descriptors1 = orb.detectAndCompute(query_img, None)
keypoints2, descriptors2 = orb.detectAndCompute(scene_img, None)

# Create BFMatcher with Hamming distance
bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)

# Match descriptors
matches = bf.match(descriptors1, descriptors2)

# Sort matches by distance (lower = better)
matches = sorted(matches, key=lambda x: x.distance)

# Introduce artificial noise:

# 1. Shuffle 10% of the matches to create mismatches
num_noisy_matches = int(len(matches) * 0.1)
random.shuffle(matches[:num_noisy_matches])

# 2. Introduce 10% completely random matches
num_fake_matches = int(len(matches) * 0.1)
for _ in range(num_fake_matches):
    idx1 = random.randint(0, len(keypoints1) - 1)
    idx2 = random.randint(0, len(keypoints2) - 1)
    fake_match = cv2.DMatch(idx1, idx2, random.uniform(50, 100))  # Random high-distance fake match
    matches.append(fake_match)

# Shuffle the matches again to mix real and noisy matches
random.shuffle(matches)

# Draw top 50 matches (including noisy ones)
result_img = cv2.drawMatches(query_img, keypoints1, scene_img, keypoints2, matches[:50], None, flags=cv2.DrawMatchesFlags_NOT_DRAW_SINGLE_POINTS)

# Display the result
plt.figure(figsize=(12, 6))
plt.imshow(result_img, cmap='gray')
plt.title('Feature Matching with Artificial Noise')
plt.axis('off')
plt.show()