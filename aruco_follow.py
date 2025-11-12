# aruco_follow.py
import cv2
import time
import numpy as np
from djitellopy import Tello

LR_KP = 0.3
FB_KP = 0.2
MAX_SPEED = 60
TARGET_MARKER_AREA = 18000
AREA_TOL = 3000
CONTROL_INTERVAL = 0.2

aruco_dict = cv2.aruco.Dictionary_get(cv2.aruco.DICT_6X6_50)
aruco_params = cv2.aruco.DetectorParameters_create()

def detect_markers(frame):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    corners, ids, _ = cv2.aruco.detectMarkers(gray, aruco_dict, parameters=aruco_params)
    return corners, ids

def marker_center_and_area(corners):
    c = corners[0].reshape((4,2))
    cx = int(np.mean(c[:,0]))
    cy = int(np.mean(c[:,1]))
    area = cv2.contourArea(c.astype(np.int32))
    return (cx, cy), area

def clamp(v, mn, mx):
    return int(max(mn, min(mx, v)))

def main():
    tello = Tello()
    tello.connect()
    print("Battery:", tello.get_battery())
    tello.streamon()
    frame_read = tello.get_frame_read()
    last_control = time.time()

    try:
        while True:
            frame = frame_read.frame
            if frame is None:
                time.sleep(0.05)
                continue
            h, w = frame.shape[:2]
            center = (w//2, h//2)
            cv2.circle(frame, center, 4, (0,255,0), -1)

            corners, ids = detect_markers(frame)
            if ids is not None:
                best_idx = 0
                best_area = 0
                for i, c in enumerate(corners):
                    area = cv2.contourArea(c.reshape((4,2)).astype(np.int32))
                    if area > best_area:
                        best_area = area
                        best_idx = i
                best_corners = [corners[best_idx]]
                best_id = ids[best_idx][0]
                (mx, my), area = marker_center_and_area(best_corners)
                cv2.aruco.drawDetectedMarkers(frame, best_corners, np.array([[best_id]]))
                cv2.circle(frame, (mx,my), 4, (255,0,0), -1)
                cv2.putText(frame, f"id:{best_id} area:{int(area)}", (10,30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,255,255),2)

                now = time.time()
                if now - last_control > CONTROL_INTERVAL:
                    last_control = now
                    err_x = mx - center[0]
                    area_err = TARGET_MARKER_AREA - area

                    lr = clamp(int(err_x * LR_KP), -MAX_SPEED, MAX_SPEED)
                    fb = clamp(int(area_err * FB_KP), -MAX_SPEED, MAX_SPEED)
                    ud = 0
                    yaw = 0
                    print(f"[control] lr={lr} fb={fb} area={int(area)} errx={err_x}")
                    tello.send_rc_control(lr, fb, ud, yaw)
                    time.sleep(0.15)
                    tello.send_rc_control(0,0,0,0)
            else:
                cv2.putText(frame, "No marker", (10,30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,0,255),2)
            cv2.imshow("Tello ArUco", frame)
            k = cv2.waitKey(1) & 0xFF
            if k == ord('q'):
                break
            if k == ord('t'):
                tello.takeoff()
            if k == ord('l'):
                tello.land()

    finally:
        try:
            tello.send_rc_control(0,0,0,0)
            tello.land()
        except Exception:
            pass
        tello.streamoff()
        cv2.destroyAllWindows()
        tello.end()

if __name__ == "__main__":
    main()
