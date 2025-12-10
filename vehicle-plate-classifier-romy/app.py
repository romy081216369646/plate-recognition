import numpy as np
import cv2
import pytesseract
from flask import Flask, request, render_template_string

# Path untuk server HuggingFace
pytesseract.pytesseract.tesseract_cmd = "/usr/bin/tesseract"

app = Flask(__name__)

# ==========================
# Preprocess untuk OCR
# ==========================
def preprocess_image(image_bytes):
    nparr = np.frombuffer(image_bytes, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

    # Resize opsional supaya lebih tajam
    img = cv2.resize(img, (400, 200))

    # Grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Noise reduction
    blur = cv2.GaussianBlur(gray, (5, 5), 0)

    # Threshold untuk memperjelas huruf
    thresh = cv2.adaptiveThreshold(
        blur, 255,
        cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
        cv2.THRESH_BINARY_INV,
        31, 2
    )

    return img, thresh

# ==========================
# OCR untuk plat
# ==========================
def read_plate_text(thresh_img):
    custom_config = r'-c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 --psm 7'
    text = pytesseract.image_to_string(thresh_img, config=custom_config)

    # bersihkan hasil
    text = text.strip().replace(" ", "").replace("\n", "")
    return text

# ==========================
# ROUTES
# ==========================
@app.route('/', methods=['GET'])
def home():
    return render_template_string('''
    <h1 style="text-align:center;">Vehicle Plate OCR</h1>
    <form method="POST" action="/predict" enctype="multipart/form-data" style="text-align:center;">
        <input type="file" name="file" required><br><br>
        <button type="submit">Read Plate</button>
    </form>
    ''')

@app.route('/predict', methods=['POST'])
def predict():
    file = request.files['file']

    # preprocess
    original, thresh = preprocess_image(file.read())

    # OCR
    plate_text = read_plate_text(thresh)

    return """
    <h2 style='text-align:center;'>Detected Plate:</h2>
    <h1 style='text-align:center; font-size:40px;'>{}</h1>
    <center><a href='/'>Back</a></center>
    """.format(plate_text)

# ==========================
# RUN SERVER
# ==========================
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=7860)
