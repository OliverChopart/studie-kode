# If you haven't installed the cv2 and pyzbar already, install the libraries: 
# pip install opencv-python
# pip install pyzbar

import cv2
from pyzbar import pyzbar

def read_barcodes(frame):
    barcodes = pyzbar.decode(frame)
    barcode_data = None
    for barcode in barcodes:
        x, y, w, h = barcode.rect
        barcode_data = barcode.data.decode('utf-8')
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
        font = cv2.FONT_HERSHEY_SIMPLEX
        cv2.putText(frame, barcode_data, (x + 6, y - 6), font, 0.5, (255, 255, 255), 1)
        print(f"Barcode data: {barcode_data}")
    return frame, barcode_data

def main():
    while True:
        camera = cv2.VideoCapture(0)
        ret, frame = camera.read()
        barcode_data = None
        while ret:
            ret, frame = camera.read()
            frame, barcode_data = read_barcodes(frame)
            cv2.imshow('Barcode/QR code reader', frame)
            if barcode_data:
                print(f"Captured Barcode: {barcode_data}")
                break
            if cv2.waitKey(1) & 0xFF == 27:  # Press 'Esc' to quit
                break
        camera.release()
        cv2.destroyAllWindows()
        
        if barcode_data:
            user_input = input("Do you want to read another barcode? (yes/no): ").strip().lower()
            if user_input != 'yes':
                break
        else:
            break

if __name__ == '__main__':
    main()



