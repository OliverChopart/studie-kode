import cv2
from pyzbar import pyzbar
import os

import os
import ctypes

# Prøv at indlæse biblioteket manuelt
try:
    ctypes.CDLL('/opt/homebrew/Cellar/zbar/0.23.93_1/lib/libzbar.dylib')
    print("zbar library loaded successfully")
except Exception as e:
    print(f"Failed to load zbar library: {e}")

os.environ['ZBAR_LIB'] = '/opt/homebrew/Cellar/zbar/0.23.93_1/lib/libzbar.dylib'
from pyzbar import pyzbar

# Resten af din kode...







os.environ['ZBAR_LIB'] = '/opt/homebrew/Cellar/zbar/0.23.93_1/lib/libzbar.dylib'
from pyzbar import pyzbar

def read_barcodes(frame):
    barcodes = pyzbar.decode(frame)
    for barcode in barcodes:
        x, y, w, h = barcode.rect
        barcode_info = barcode.data.decode('utf-8')
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
        font = cv2.FONT_HERSHEY_SIMPLEX
        cv2.putText(frame, barcode_info, (x + 6, y - 6), font, 0.5, (255, 255, 255), 1)
        print(f"Barcode data: {barcode_info}")
    return frame

def main():
    print("Starting main function")
    camera = cv2.VideoCapture(0)
    if not camera.isOpened():
        print("Kunne ikke åbne kamera")
        return
    
    print("Camera opened")
    ret, frame = camera.read()
    print(f"Initial frame read: {'Success' if ret else 'Failed'}")
    
    while ret:
        print("In main loop")
        ret, frame = camera.read()
        frame = read_barcodes(frame)
        cv2.imshow('Barcode/QR code reader', frame)
        if cv2.waitKey(1) & 0xFF == 27:  # Press 'Esc' to quit
            break
    
    print("Exiting main loop")
    camera.release()
    cv2.destroyAllWindows()

if __name__ == '__main__':
    main()
    
    # Test med statisk billede
    print("\nTesting with static image:")
    img = cv2.imread('path_to_image_with_barcode.png')
    if img is None:
        print("Kunne ikke læse testbilledet")
    else:
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        barcodes = pyzbar.decode(gray)
        for barcode in barcodes:
            print(f"Found {barcode.type} with data {barcode.data.decode('utf-8')}")