import cv2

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

def show_camera(cam_idx):
    cap = cv2.VideoCapture(cam_idx)
    if not cap.isOpened():
        print("Failed to open camera.")
        return
    print("Press 'Q' in the window to quit.")
    while True:
        ret, frame = cap.read()
        if not ret:
            print("Failed to grab frame.")
            break
        cv2.imshow('Camera Viewpoint Test', frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    cap.release()
    cv2.destroyAllWindows()

def main():
    cam_idx = select_camera()
    show_camera(cam_idx)

if __name__ == "__main__":
    main()
