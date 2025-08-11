import cv2
import numpy as np

def read_barcode(image_path):
    img = cv2.imread(image_path)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Apply thresholding to isolate the barcode
    thresh = cv2.threshold(gray, 128, 255, cv2.THRESH_BINARY_INV)[1]

    # Find contours of the barcode
    contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    # Assuming the largest contour is the barcode
    largest_contour = max(contours, key=cv2.contourArea)
    x, y, w, h = cv2.boundingRect(largest_contour)
    barcode_region = gray[y:y+h, x:x+w]

    # Extract barcode data (simplified approach)
    # This step would typically involve complex pattern recognition and decoding algorithms
    # Here, we're just demonstrating a basic idea:
    barcode_data = ""
    for row in barcode_region:
        for pixel in row:
            barcode_data += "1" if pixel > 128 else "0"

    # Decode the binary string (requires knowledge of the barcode type)
    # This part would depend on the specific barcode format (e.g., EAN-13, UPC-A, etc.)
    # You'd need to implement decoding algorithms for each format.

    return barcode_data

# Example usage:
image_path = r"/Users/oliverchopart/Desktop/VENV/WS/Barkode/ "
barcode_data = read_barcode(image_path)
print(barcode_data)
