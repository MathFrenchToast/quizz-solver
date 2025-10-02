import cv2
import pytesseract

# if you want local OCR and using a text only LLM

def extract_text_from_image(image):
    # Convert to RGB for pytesseract
    rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    text = pytesseract.image_to_string(rgb)
    return text

if __name__ == "__main__":
    # Example usage: load an image and extract text
    img_path = input("Enter image path: ")
    image = cv2.imread(img_path)
    if image is not None:
        text = extract_text_from_image(image)
        print("Extracted text:")
        print(text)
    else:
        print("Failed to load image.")
