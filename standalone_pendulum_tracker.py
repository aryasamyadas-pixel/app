#!/usr/bin/env python3
"""
Double Pendulum Chaos Tracker - Standalone Version
===================================================

A robust Python script for tracking double pendulum motion in real-time
from an IP camera stream, with intelligent frame-drop handling and 
chaotic path visualization.

Author: Created with Emergent AI
Date: 2025
Purpose: Science Exhibition Double Pendulum Project

Requirements:
    pip install opencv-python numpy matplotlib

Usage:
    python standalone_pendulum_tracker.py

Camera URL: http://192.168.29.42:8080/video

Features:
- Real-time color detection (blue & green circles)
- Motion-triggered tracking (ignores vibrations)
- Frame-drop resilient (no straight lines)
- Smooth path interpolation
- Dual visualization (simple + chaotic paths)

Press 'q' to quit, 'r' to reset, 's' to save paths
"""

import cv2
import numpy as np
from collections import deque
import time
import sys

# ============================================================================
# ADJUSTABLE PARAMETERS - MODIFY THESE FOR YOUR SETUP
# ============================================================================

# Camera Configuration
CAMERA_URL = "http://192.168.29.42:8080/video"

# HSV Color Ranges for Blue Circle (First Pendulum)
BLUE_HSV_LOWER = np.array([100, 100, 100])
BLUE_HSV_UPPER = np.array([130, 255, 255])

# HSV Color Ranges for Green Circle (Second Pendulum)
GREEN_HSV_LOWER = np.array([40, 50, 50])
GREEN_HSV_UPPER = np.array([80, 255, 255])

# Motion Detection Parameters
MOTION_THRESHOLD = 5.0  # Minimum pixel distance to detect motion
MOTION_START_FRAMES = 5  # Consecutive motion frames to start tracking
MOTION_STOP_FRAMES = 30  # Frames without motion to stop tracking

# Path Parameters
MAX_PATH_LENGTH = 500  # Maximum points in path trail
MAX_GAP_FRAMES = 10    # Maximum frames to interpolate when detection lost
MIN_CIRCLE_AREA = 100  # Minimum contour area (pixels)

# Smoothing Parameters
SMOOTHING_WINDOW = 5   # Frames for position smoothing

# Display Parameters
DISPLAY_WIDTH = 1600
DISPLAY_HEIGHT = 900

# ============================================================================
# TRACKER CLASS
# ============================================================================

class DoublePendulumTracker:
    """
    Tracks two colored circles representing a double pendulum system.
    Handles frame drops, motion detection, and path visualization.
    """
    
    def __init__(self):
        # Position storage
        self.blue_positions = deque(maxlen=MAX_PATH_LENGTH)
        self.green_positions = deque(maxlen=MAX_PATH_LENGTH)
        
        # Last known positions
        self.last_blue = None
        self.last_green = None
        
        # Frame tracking
        self.frame_count = 0
        self.last_detection_frame = {'blue': 0, 'green': 0}
        
        # Motion detection
        self.motion_history = deque(maxlen=MOTION_START_FRAMES * 2)
        self.motion_started = False
        self.frames_without_motion = 0
        
        # Statistics
        self.start_time = time.time()
        self.total_frames = 0
        
    def detect_circle(self, frame, hsv_lower, hsv_upper, color_name):
        """
        Detect a colored circle in the frame using HSV color space.
        
        Args:
            frame: Input BGR image
            hsv_lower: Lower HSV threshold (numpy array)
            hsv_upper: Upper HSV threshold (numpy array)
            color_name: Name for debugging (string)
            
        Returns:
            (x, y) tuple if circle found, None otherwise
        """
        # Convert to HSV color space
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        
        # Create color mask
        mask = cv2.inRange(hsv, hsv_lower, hsv_upper)
        
        # Morphological operations to reduce noise
        kernel = np.ones((5, 5), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        
        # Find contours
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if contours:
            # Get the largest contour
            largest_contour = max(contours, key=cv2.contourArea)
            
            if cv2.contourArea(largest_contour) > MIN_CIRCLE_AREA:
                # Calculate centroid
                M = cv2.moments(largest_contour)
                if M[\"m00\"] != 0:
                    cx = int(M[\"m10\"] / M[\"m00\"])
                    cy = int(M[\"m01\"] / M[\"m00\"])
                    return (cx, cy)
        
        return None
    
    def check_motion(self, current_pos, last_pos):
        """
        Check if there's significant motion between two positions.
        
        Args:
            current_pos: (x, y) tuple
            last_pos: (x, y) tuple
            
        Returns:
            Boolean indicating if motion exceeds threshold
        """
        if last_pos is None or current_pos is None:
            return False
        
        distance = np.sqrt(
            (current_pos[0] - last_pos[0])**2 + 
            (current_pos[1] - last_pos[1])**2
        )
        return distance > MOTION_THRESHOLD
    
    def should_interpolate(self, color):
        """
        Determine if we should interpolate positions based on frame gap.
        
        Args:
            color: 'blue' or 'green'
            
        Returns:
            Boolean indicating if interpolation should occur
        """
        frame_gap = self.frame_count - self.last_detection_frame[color]
        return 1 < frame_gap <= MAX_GAP_FRAMES
    
    def interpolate_position(self, pos1, pos2, steps):
        """
        Generate smoothly interpolated positions between two points.
        
        Args:
            pos1: Starting (x, y) tuple
            pos2: Ending (x, y) tuple
            steps: Number of interpolation steps
            
        Returns:
            List of (x, y) tuples
        """
        if pos1 is None or pos2 is None:
            return []
        
        positions = []
        for i in range(1, steps):
            t = i / steps
            x = int(pos1[0] + (pos2[0] - pos1[0]) * t)
            y = int(pos1[1] + (pos2[1] - pos1[1]) * t)
            positions.append((x, y))
        
        return positions
    
    def process_frame(self, frame):
        """
        Process a single frame: detect circles, update paths, handle motion.
        
        Args:
            frame: Input BGR image
            
        Returns:
            Dictionary with detection results and display frame
        """
        self.frame_count += 1
        self.total_frames += 1
        
        # Detect circles
        blue_pos = self.detect_circle(frame, BLUE_HSV_LOWER, BLUE_HSV_UPPER, \"Blue\")
        green_pos = self.detect_circle(frame, GREEN_HSV_LOWER, GREEN_HSV_UPPER, \"Green\")
        
        # Check for motion to start/stop tracking
        has_motion = False
        if blue_pos and self.last_blue:
            has_motion = has_motion or self.check_motion(blue_pos, self.last_blue)
        if green_pos and self.last_green:
            has_motion = has_motion or self.check_motion(green_pos, self.last_green)
        
        # Update motion history
        if blue_pos or green_pos:
            self.motion_history.append(has_motion)
        
        # Start tracking if consistent motion detected
        if not self.motion_started:
            if len(self.motion_history) >= MOTION_START_FRAMES:
                motion_count = sum(list(self.motion_history)[-MOTION_START_FRAMES:])
                if motion_count >= MOTION_START_FRAMES - 1:
                    self.motion_started = True
                    print(\"[INFO] Motion detected - tracking started!\")\
        else:
            # Stop tracking if no motion for extended period
            if not has_motion:
                self.frames_without_motion += 1
                if self.frames_without_motion > MOTION_STOP_FRAMES:
                    print(\"[INFO] Motion stopped - tracking paused\")\n                    # Don't stop completely, just pause accumulation
            else:
                self.frames_without_motion = 0
        
        # Create display frame
        display_frame = frame.copy()
        
        # Process blue circle (first pendulum)
        if blue_pos and self.motion_started:
            # Interpolate if there was a gap
            if self.last_blue and self.should_interpolate('blue'):
                frame_gap = self.frame_count - self.last_detection_frame['blue']
                interpolated = self.interpolate_position(self.last_blue, blue_pos, frame_gap)
                for pos in interpolated:
                    self.blue_positions.append(pos)
            
            # Add current position
            self.blue_positions.append(blue_pos)
            self.last_blue = blue_pos
            self.last_detection_frame['blue'] = self.frame_count
            
            # Draw on frame
            cv2.circle(display_frame, blue_pos, 15, (255, 0, 0), -1)
            cv2.circle(display_frame, blue_pos, 20, (255, 255, 255), 2)
            cv2.putText(display_frame, \"BLUE\", (blue_pos[0] - 30, blue_pos[1] - 25),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
        
        # Process green circle (second pendulum - chaotic)
        if green_pos and self.motion_started:
            # Interpolate if there was a gap
            if self.last_green and self.should_interpolate('green'):
                frame_gap = self.frame_count - self.last_detection_frame['green']
                interpolated = self.interpolate_position(self.last_green, green_pos, frame_gap)
                for pos in interpolated:
                    self.green_positions.append(pos)
            
            # Add current position
            self.green_positions.append(green_pos)
            self.last_green = green_pos
            self.last_detection_frame['green'] = self.frame_count
            
            # Draw on frame
            cv2.circle(display_frame, green_pos, 15, (0, 255, 0), -1)
            cv2.circle(display_frame, green_pos, 20, (255, 255, 255), 2)
            cv2.putText(display_frame, \"GREEN\", (green_pos[0] - 35, green_pos[1] - 25),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
        
        # Update last positions for motion detection
        if blue_pos:
            self.last_blue = blue_pos
        if green_pos:
            self.last_green = green_pos
        
        return {
            'frame': display_frame,
            'blue_detected': blue_pos is not None,
            'green_detected': green_pos is not None,
            'motion_started': self.motion_started
        }
    
    def draw_path_visualization(self, width, height, positions, color, title):
        """
        Create a visualization canvas for the pendulum path.
        
        Args:
            width: Canvas width
            height: Canvas height
            positions: List of (x, y) tuples
            color: BGR color tuple
            title: Title text
            
        Returns:
            Canvas image (numpy array)
        """
        # Create black canvas
        canvas = np.zeros((height, width, 3), dtype=np.uint8)
        
        if len(positions) < 2:
            # Draw title and waiting message
            cv2.putText(canvas, title, (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
            cv2.putText(canvas, \"Waiting for motion...\", (10, height - 20),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (128, 128, 128), 1)
            return canvas
        
        # Find bounds for scaling
        positions_array = np.array(positions)
        min_x, min_y = positions_array.min(axis=0)
        max_x, max_y = positions_array.max(axis=0)
        
        # Calculate scaling
        padding = 40
        scale_x = (width - 2 * padding) / (max_x - min_x + 1)
        scale_y = (height - 2 * padding) / (max_y - min_y + 1)
        scale = min(scale_x, scale_y)
        
        # Calculate center offset
        center_x = width // 2
        center_y = height // 2
        data_width = (max_x - min_x) * scale
        data_height = (max_y - min_y) * scale
        offset_x = center_x - data_width / 2 - min_x * scale
        offset_y = center_y - data_height / 2 - min_y * scale
        
        # Draw grid
        grid_color = (30, 30, 30)
        for i in range(0, width, 50):
            cv2.line(canvas, (i, 0), (i, height), grid_color, 1)
        for i in range(0, height, 50):
            cv2.line(canvas, (0, i), (width, i), grid_color, 1)
        
        # Draw path with gradient
        for i in range(1, len(positions)):
            x1, y1 = positions[i - 1]
            x2, y2 = positions[i]
            
            # Scale positions
            sx1 = int(x1 * scale + offset_x)
            sy1 = int(y1 * scale + offset_y)
            sx2 = int(x2 * scale + offset_x)
            sy2 = int(y2 * scale + offset_y)
            
            # Gradient effect (fade from dark to bright)
            alpha = i / len(positions)
            line_color = tuple(int(c * alpha) for c in color)
            thickness = max(1, int(1 + alpha * 2))
            
            cv2.line(canvas, (sx1, sy1), (sx2, sy2), line_color, thickness)
        
        # Draw current position with glow
        last_x, last_y = positions[-1]
        sx = int(last_x * scale + offset_x)
        sy = int(last_y * scale + offset_y)
        
        # Outer glow
        cv2.circle(canvas, (sx, sy), 12, color, 2)
        # Inner filled circle
        cv2.circle(canvas, (sx, sy), 6, color, -1)
        
        # Draw title and info
        cv2.putText(canvas, title, (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        cv2.putText(canvas, f\"Points: {len(positions)}\", (10, height - 20),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (200, 200, 200), 1)
        
        return canvas
    
    def reset(self):
        \"\"\"Reset all tracking data.\"\"\"\n        self.blue_positions.clear()
        self.green_positions.clear()
        self.last_blue = None
        self.last_green = None
        self.motion_started = False
        self.motion_history.clear()
        self.frames_without_motion = 0
        print(\"[INFO] Tracker reset\")
    
    def get_stats(self):
        \"\"\"Get tracking statistics.\"\"\"\n        elapsed_time = time.time() - self.start_time
        fps = self.total_frames / elapsed_time if elapsed_time > 0 else 0
        return {
            'fps': fps,
            'blue_points': len(self.blue_positions),
            'green_points': len(self.green_positions),
            'motion_started': self.motion_started,
            'elapsed_time': elapsed_time
        }

# ============================================================================
# MAIN APPLICATION
# ============================================================================

def main():
    \"\"\"Main application loop.\"\"\"\n    print(\"=\"*70)
    print(\"Double Pendulum Chaos Tracker\")
    print(\"=\"*70)
    print(f\"Camera URL: {CAMERA_URL}\")
    print(f\"Blue HSV: {BLUE_HSV_LOWER} - {BLUE_HSV_UPPER}\")
    print(f\"Green HSV: {GREEN_HSV_LOWER} - {GREEN_HSV_UPPER}\")
    print(f\"Motion Threshold: {MOTION_THRESHOLD} pixels\")
    print(\"=\"*70)
    print(\"\\nControls:\")
    print(\"  'q' - Quit\")
    print(\"  'r' - Reset tracking\")
    print(\"  's' - Save screenshot\")
    print(\"  'p' - Pause/Resume\")
    print(\"=\"*70)
    print(\"\\n[INFO] Attempting to connect to camera...\")
    
    # Initialize tracker
    tracker = DoublePendulumTracker()
    
    # Connect to camera
    cap = cv2.VideoCapture(CAMERA_URL)
    
    if not cap.isOpened():
        print(\"[ERROR] Cannot connect to camera!\")
        print(f\"[ERROR] Please check if {CAMERA_URL} is accessible\")
        print(\"[ERROR] Make sure your IP camera app is running\")
        sys.exit(1)
    
    print(\"[SUCCESS] Connected to camera!\\n\")
    print(\"[INFO] Waiting for colored circles and motion...\\n\")
    
    paused = False
    frame_skip = 0
    
    try:
        while True:
            if not paused:
                # Read frame
                ret, frame = cap.read()
                
                if not ret:
                    print(\"[WARNING] Failed to read frame, attempting reconnect...\")
                    cap.release()
                    time.sleep(2)
                    cap = cv2.VideoCapture(CAMERA_URL)
                    continue
                
                # Process frame
                result = tracker.process_frame(frame)
                
                # Create visualizations
                path_height = 400
                path_width = 500
                
                blue_path_vis = tracker.draw_path_visualization(
                    path_width, path_height,
                    list(tracker.blue_positions),
                    (255, 100, 50),  # Blue color
                    \"Blue Pendulum Path\"
                )
                
                green_path_vis = tracker.draw_path_visualization(
                    path_width, path_height,
                    list(tracker.green_positions),
                    (50, 255, 100),  # Green color
                    \"Green Pendulum Chaotic Path\"
                )
                
                # Resize camera frame to match path height
                camera_aspect = frame.shape[1] / frame.shape[0]
                camera_width = int(path_height * camera_aspect)
                camera_resized = cv2.resize(result['frame'], (camera_width, path_height))
                
                # Add status overlay to camera feed
                status_text = \"TRACKING\" if tracker.motion_started else \"WAITING\"
                status_color = (0, 255, 0) if tracker.motion_started else (0, 165, 255)
                cv2.putText(camera_resized, status_text, (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 1, status_color, 2)
                
                # Detection indicators
                y_offset = 60
                if result['blue_detected']:
                    cv2.putText(camera_resized, \"BLUE DETECTED\", (10, y_offset),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 100, 50), 2)
                    y_offset += 30
                if result['green_detected']:
                    cv2.putText(camera_resized, \"GREEN DETECTED\", (10, y_offset),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (50, 255, 100), 2)
                
                # Get stats
                stats = tracker.get_stats()
                stats_text = f\"FPS: {stats['fps']:.1f} | Blue: {stats['blue_points']} | Green: {stats['green_points']}\"
                cv2.putText(camera_resized, stats_text, (10, path_height - 10),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
                
                # Combine all visualizations horizontally
                # Stack camera and paths side by side
                top_row = np.hstack([camera_resized, blue_path_vis, green_path_vis])
                
                # Display
                cv2.imshow('Double Pendulum Chaos Tracker', top_row)
            else:
                # Paused - just wait
                time.sleep(0.1)
                cv2.waitKey(1)
            
            # Handle keyboard input
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord('q'):
                print(\"\\n[INFO] Quitting...\")
                break
            elif key == ord('r'):
                tracker.reset()
            elif key == ord('s'):
                timestamp = time.strftime(\"%Y%m%d_%H%M%S\")
                filename = f\"pendulum_capture_{timestamp}.png\"
                cv2.imwrite(filename, top_row)
                print(f\"[INFO] Screenshot saved: {filename}\")
            elif key == ord('p'):
                paused = not paused
                print(f\"[INFO] {'Paused' if paused else 'Resumed'}\")
    
    except KeyboardInterrupt:
        print(\"\\n[INFO] Interrupted by user\")
    
    finally:
        # Cleanup
        cap.release()
        cv2.destroyAllWindows()
        
        # Print final stats
        stats = tracker.get_stats()
        print(\"\\n\" + \"=\"*70)
        print(\"Final Statistics\")
        print(\"=\"*70)
        print(f\"Total Runtime: {stats['elapsed_time']:.1f} seconds\")
        print(f\"Average FPS: {stats['fps']:.1f}\")
        print(f\"Blue Path Points: {stats['blue_points']}\")
        print(f\"Green Path Points: {stats['green_points']}\")
        print(\"=\"*70)
        print(\"\\nThank you for using Double Pendulum Chaos Tracker!\")

if __name__ == \"__main__\":
    main()
