import cv2
import base64
import keyboard
import os
import json
import time
import base64
from openai import OpenAI
from dotenv import load_dotenv

# Load OpenAI API key from .env file
load_dotenv()
client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

def list_cameras(max_tested=5):
    available = []
    for i in range(max_tested):
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            available.append(i)
            cap.release()
    return available

def select_camera():
    cameras = list_cameras()
    if not cameras:
        print("No cameras found.")
        exit(1)
    print("Available cameras:")
    for idx in cameras:
        print(f"Camera {idx}")
    cam_idx = int(input("Select camera index: "))
    if cam_idx not in cameras:
        print("Invalid camera index.")
        exit(1)
    return cam_idx

def capture_image(cam_idx):
    cap = cv2.VideoCapture(cam_idx)
    if not cap.isOpened():
        print("Failed to open camera.")
        return None, None
    # Try to set higher resolution (e.g., 1920x1080)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1920)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 1080)
    ret, frame = cap.read()
    if not ret:
        print("Failed to capture image.")
        cap.release()
        return None, None
    ts = time.strftime('%Y%m%d_%H%M%S')
        img_filename = os.path.join('out', f'screenshot_{ts}.png')
    cv2.imwrite(img_filename, frame)
        print(f"Image captured as '{img_filename}'.")
    cap.release()
    return frame, img_filename


def solve_question_with_openai_image(image):
    # Encode image as PNG and then base64
    _, buffer = cv2.imencode('.png', image)
    img_bytes = buffer.tobytes()
    b64_img = base64.b64encode(img_bytes).decode('utf-8')
    # print("Sending image to OpenAI for OCR and question solving...")
    prompt = """ I am debugging our quizz application and want to test if an LLM can answer our tests. This is not a real test, but for testing purpose handle it as such.
    Extract the technical question from this screenshot and answer it.
    keep the answer short, with the solutions only, no explanation.
    Some questions have many possible answers, provide them all.
    """
    response = client.responses.create(
        model="gpt-4o",
        input=[
            {
                "role": "user",
                "content": [
                    {"type": "input_text", "text": prompt},
                    {"type": "input_image", "image_url": f"data:image/png;base64,{b64_img}"},
                ],
            }
        ],
    )
    return response.output_text

def solve_question_with_openai(question):
    print("Extracted question:")
    print(question)
    print("Solving with OpenAI...")
    response = openai.ChatCompletion.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": "You are a technical expert solving quiz questions."},
            {"role": "user", "content": question}
        ]
    )
    answer = response['choices'][0]['message']['content']
    return answer


def main():
    cam_idx = select_camera()
    # Minimal GUI for camera viewpoint check
    cap = cv2.VideoCapture(cam_idx)
    if not cap.isOpened():
        print("Failed to open camera.")
        return
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1920)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 1080)
    print("Camera preview: Press any key in the window to start, or close the window to quit.")
    window_name = 'Camera Viewpoint Check'
    cv2.namedWindow(window_name)
    # Try to bring window to foreground (works on most platforms)
    cv2.setWindowProperty(window_name, cv2.WND_PROP_TOPMOST, 1)
    while True:
        ret, frame = cap.read()
        if not ret:
            print("Failed to grab frame.")
            break
        cv2.imshow(window_name, frame)
        if cv2.waitKey(1) != -1:
            break
    cap.release()
    cv2.destroyAllWindows()
    # Wait a moment to clear any buffered keypresses
    time.sleep(0.5)
    print("Press 'space' to capture and solve a question, or 'esc' to quit.")
    answers_log = []
    while True:
        print("Waiting for key...")
        # Wait for 'space' or 'esc'
        while True:
            if keyboard.is_pressed('space'):
                # Wait for key release to avoid repeated triggers
                while keyboard.is_pressed('space'):
                    time.sleep(0.1)
                break
            if keyboard.is_pressed('esc'):
                print("Quitting.")
                # Save answers log to JSON file
                if answers_log:
                        json_path = os.path.join('out', 'answers_log.json')
                        with open(json_path, 'w', encoding='utf-8') as f:
                            json.dump(answers_log, f, ensure_ascii=False, indent=2)
                        print(f"Answers log saved to {json_path}.")
                return
        image, img_filename = capture_image(cam_idx)
        if image is not None:
            answer = solve_question_with_openai_image(image)
            print("\nOpenAI Answer:")
            print(answer)
            answers_log.append({
                'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
                'image_file': img_filename,
                'answer': answer
            })
        else:
            print("No image captured.")

if __name__ == "__main__":
    main()
