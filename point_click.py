# point_click.py
import cv2
import time
import numpy as np
from djitellopy import Tello

SPEED_SCALE = 0.2
MAX_VEL = 50
MOVE_TIME = 0.3
CENTER_TOLERANCE_PX = 30

click_point = None

def on_mouse(event, x, y, flags, param):
    global click_point
    if event == cv2.EVENT_LBUTTONDOWN:
        click_point = (int(x), int(y))
        print(f"[mouse] click at {click_point}")

def pixel_to_rc(center, point, frame_shape):
    (w, h) = (frame_shape[1], frame_shape[0])
    cx, cy = center
    px, py = point
    dx = px - cx
    dy = cy - py
    lr = int(np.clip(dx * SPEED_SCALE, -MAX_VEL, MAX_VEL))
    fb = int(np.clip(dy * SPEED_SCALE, -MAX_VEL, MAX_VEL))
    return lr, fb, 0, 0

def main():
    global click_point
    tello = Tello()
    tello.connect()
    print("Battery:", tello.get_battery())
    tello.streamon()
    frame_read = tello.get_frame_read()

    cv2.namedWindow("Tello")
    cv2.setMouseCallback("Tello", on_mouse)

    try:
        while True:
            frame = frame_read.frame
            if frame is None:
                time.sleep(0.05)
                continue
            h, w = frame.shape[:2]
            center = (w // 2, h // 2)
            cv2.circle(frame, center, 4, (0,255,0), -1)

            if click_point:
                cv2.circle(frame, click_point, 6, (0,0,255), 2)
                cv2.line(frame, center, click_point, (255,0,0), 1)
                dx = click_point[0] - center[0]
                dy = click_point[1] - center[1]
                dist_px = np.hypot(dx, dy)
                if dist_px < CENTER_TOLERANCE_PX:
                    tello.send_rc_control(0,0,0,0)
                    click_point = None
                else:
                    lr, fb, ud, yaw = pixel_to_rc(center, click_point, frame.shape)
                    tello.send_rc_control(lr, fb, ud, yaw)
                    time.sleep(MOVE_TIME)
                    tello.send_rc_control(0,0,0,0)

            cv2.imshow("Tello", frame)
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            if key == ord('t'):
                tello.takeoff()
            if key == ord('l'):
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
