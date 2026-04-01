import cv2
import mediapipe as mp
import os

# ================== SET VIDEO PATH ==================
video_path = r"C:\Users\haris\OneDrive\Desktop\Cricketproject\video.mp4"

if not os.path.exists(video_path):
    print("Error: Video file not found")
    exit()

# ================== INITIALIZE ==================
mp_pose = mp.solutions.pose
pose = mp_pose.Pose()
mp_drawing = mp.solutions.drawing_utils

cap = cv2.VideoCapture(video_path)

# ================== VARIABLES ==================
prev_foot_x = None
movement_list = []

prev_head_y = None
head_movement = []

prev_wx = None
prev_wy = None

print("Video loaded successfully")

# ================== MAIN LOOP ==================
while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = pose.process(rgb)

    if result.pose_landmarks:
        landmarks = result.pose_landmarks.landmark

        # ---------- FOOT TRACKING ----------
        left_foot = landmarks[mp_pose.PoseLandmark.LEFT_FOOT_INDEX]
        fx, fy = left_foot.x, left_foot.y

        fx_pixel = int(fx * frame.shape[1])
        fy_pixel = int(fy * frame.shape[0])
        cv2.circle(frame, (fx_pixel, fy_pixel), 8, (0, 255, 0), -1)

        if prev_foot_x is not None:
            movement_list.append(abs(fx - prev_foot_x))

        prev_foot_x = fx

        # ---------- HEAD TRACKING ----------
        nose = landmarks[mp_pose.PoseLandmark.NOSE]
        hy = nose.y

        if prev_head_y is not None:
            head_movement.append(abs(hy - prev_head_y))

        prev_head_y = hy

        # ---------- SHOT CLASSIFICATION ----------
        wrist = landmarks[mp_pose.PoseLandmark.RIGHT_WRIST]
        wx, wy = wrist.x, wrist.y

        shot = "Detecting..."

        if prev_wx is not None and prev_wy is not None:
            dx = wx - prev_wx
            dy = wy - prev_wy

            if abs(dx) < 0.01 and dy < -0.02:
                shot = "Lofted Shot"

            elif abs(dx) > 0.02 and abs(dy) < 0.01:
                shot = "Pull Shot"

            elif dx > 0.02:
                shot = "Straight Drive"

            elif abs(dx) < 0.01 and abs(dy) < 0.01:
                shot = "Defensive Shot"

        prev_wx, prev_wy = wx, wy

        # ---------- ANALYSIS ----------
        if len(movement_list) > 10:
            avg_movement = sum(movement_list) / len(movement_list)

            if avg_movement < 0.01:
                cv2.putText(frame, "LBW Risk: Poor Footwork",
                            (50, 50), cv2.FONT_HERSHEY_SIMPLEX,
                            1, (0, 0, 255), 2)
            else:
                cv2.putText(frame, "Good Footwork",
                            (50, 50), cv2.FONT_HERSHEY_SIMPLEX,
                            1, (0, 255, 0), 2)

        if len(head_movement) > 10:
            avg_head = sum(head_movement) / len(head_movement)

            if avg_head > 0.01:
                cv2.putText(frame, "Head Unstable",
                            (50, 100), cv2.FONT_HERSHEY_SIMPLEX,
                            1, (0, 0, 255), 2)

        # ---------- DISPLAY SHOT ----------
        cv2.putText(frame, f"Shot: {shot}",
                    (50, 150), cv2.FONT_HERSHEY_SIMPLEX,
                    1, (255, 255, 0), 2)

        # ---------- DRAW SKELETON ----------
        mp_drawing.draw_landmarks(
            frame,
            result.pose_landmarks,
            mp_pose.POSE_CONNECTIONS
        )

    # Show video
    cv2.imshow("Cricket AI Analysis", frame)

    if cv2.waitKey(1) & 0xFF == 27:
        break

# ================== CLEANUP ==================
cap.release()
cv2.destroyAllWindows()