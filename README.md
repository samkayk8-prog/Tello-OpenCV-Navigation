# Tello Computer Vision Project
This project implements two interactive computer vision applications for the DJI Tello drone using Python, OpenCV, and djitellopy.

## Features
1. **Point-and-Click Flying** (`point_click.py`) – Click in the camera feed to make the drone move toward that position.
2. **ArUco Marker Tracking** (`aruco_follow.py`) – Detects and follows ArUco markers automatically.

## Installation
```bash
pip install -r requirements.txt
```

## Running
Connect your computer to the Tello Wi-Fi, then run either:
```bash
python point_click.py
```
or
```bash
python aruco_follow.py
```
Press **t** to take off, **l** to land, and **q** to quit.
