import tkinter as tk
from tkinter import messagebox
from inference_sdk import InferenceHTTPClient
import cv2
import emailer
# ------------------ Firebase ------------------
import firebase_admin
from firebase_admin import credentials, db

cred = credentials.Certificate("Key.json")
firebase_admin.initialize_app(cred, {
    "databaseURL": "https://ai-based-drone-detection-default-rtdb.firebaseio.com/"
})

ref = db.reference("NAGGRIROBO/ROBO1")
# -------------------------------------------------

API_KEY = "HfqAqCcq8uzY7qXFsAwB"
MODEL_ID = "fire-b4gzb/2"

client = InferenceHTTPClient(
    api_url="https://detect.roboflow.com",
    api_key=API_KEY
)

def start_webcam():
    cap = cv2.VideoCapture(0)

    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # ------------------ YOLO Detection ------------------
        results = client.infer(frame, model_id=MODEL_ID)

        # Update Firebase Based on Detection
        if len(results["predictions"]) > 0:
            print(results)
            ref.set("UP")   # fire detected
        else:
            ref.set("")     # No fire detected
        # -----------------------------------------------------

        # Draw detection boxes
        for p in results["predictions"]:
            x, y = int(p["x"]), int(p["y"])
            w, h = int(p["width"]), int(p["height"])
            x1, y1 = x - w // 2, y - h // 2
            x2, y2 = x + w // 2, y + h // 2

            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(frame, f"{p['class']} {p['confidence']:.2f}",
                        (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX,
                        0.7, (0, 255, 0), 2)
            
        cv2.imshow("Live Fire Detection", frame)
        cv2.imwrite("./profile/fire_img.jpg", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()
    ref.set("")   # Clear firebase when webcam stops


# ------------------ GUI ------------------
root = tk.Tk()
root.title("Fire Detection - Control Panel")
root.geometry("400x200")

tk.Label(root, text="Fire Detection System", font=("Arial", 16)).pack(pady=20)

tk.Button(root, text="Start Live Webcam Detection",
          font=("Arial", 14), command=start_webcam).pack()

tk.Label(root, text="Press 'Q' in the webcam window to stop.", font=("Arial", 10)).pack(pady=10)

root.mainloop()
