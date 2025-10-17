from fastapi import FastAPI, APIRouter, WebSocket, WebSocketDisconnect
from fastapi.responses import StreamingResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List
import uuid
from datetime import datetime, timezone
import cv2
import numpy as np
import asyncio
import json
from collections import deque
import requests
import time
from io import BytesIO
from PIL import Image
import base64

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Define Models
class StatusCheck(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_name: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class StatusCheckCreate(BaseModel):
    client_name: str

class PendulumConfig(BaseModel):
    # Camera configuration
    camera_url: str = "http://192.168.29.42:8080/video"
    
    # HSV ranges for blue circle (first pendulum)
    blue_hsv_lower: List[int] = [100, 100, 100]
    blue_hsv_upper: List[int] = [130, 255, 255]
    
    # HSV ranges for green circle (second pendulum)
    green_hsv_lower: List[int] = [40, 50, 50]
    green_hsv_upper: List[int] = [80, 255, 255]
    
    # Motion detection threshold
    motion_threshold: float = 5.0
    
    # Smoothing parameters
    smoothing_window: int = 5
    max_gap_frames: int = 10
    
    # Path parameters
    max_path_length: int = 500
    interpolate_gaps: bool = True

# Global configuration
config = PendulumConfig()

# Tracking state
class PendulumTracker:
    def __init__(self):
        self.blue_positions = deque(maxlen=config.max_path_length)
        self.green_positions = deque(maxlen=config.max_path_length)
        self.blue_positions_with_time = deque(maxlen=config.max_path_length)
        self.green_positions_with_time = deque(maxlen=config.max_path_length)
        self.last_blue = None
        self.last_green = None
        self.motion_started = False
        self.frame_count = 0
        self.last_detection_frame = {'blue': 0, 'green': 0}
        self.motion_history = deque(maxlen=30)
        
    def detect_circle(self, frame, hsv_lower, hsv_upper):
        """Detect colored circle in frame using HSV color space"""
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        mask = cv2.inRange(hsv, np.array(hsv_lower), np.array(hsv_upper))
        
        # Morphological operations to reduce noise
        kernel = np.ones((5, 5), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        
        # Find contours
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        if contours:
            # Get the largest contour
            largest_contour = max(contours, key=cv2.contourArea)
            if cv2.contourArea(largest_contour) > 100:
                M = cv2.moments(largest_contour)
                if M["m00"] != 0:
                    cx = int(M["m10"] / M["m00"])
                    cy = int(M["m01"] / M["m00"])
                    return (cx, cy)
        return None
    
    def check_motion(self, current_pos, last_pos):
        """Check if there's significant motion"""
        if last_pos is None or current_pos is None:
            return False
        distance = np.sqrt((current_pos[0] - last_pos[0])**2 + (current_pos[1] - last_pos[1])**2)
        return distance > config.motion_threshold
    
    def should_interpolate(self, color):
        """Determine if we should interpolate based on frame gap"""
        frame_gap = self.frame_count - self.last_detection_frame[color]
        return frame_gap <= config.max_gap_frames and frame_gap > 1
    
    def interpolate_position(self, pos1, pos2, steps):
        """Generate interpolated positions between two points"""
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
        """Process a single frame and return tracking data"""
        self.frame_count += 1
        current_time = time.time()
        
        # Detect circles
        blue_pos = self.detect_circle(frame, config.blue_hsv_lower, config.blue_hsv_upper)
        green_pos = self.detect_circle(frame, config.green_hsv_lower, config.green_hsv_upper)
        
        # Check for motion to start tracking
        if not self.motion_started:
            if blue_pos or green_pos:
                has_motion = False
                if blue_pos and self.last_blue:
                    has_motion = has_motion or self.check_motion(blue_pos, self.last_blue)
                if green_pos and self.last_green:
                    has_motion = has_motion or self.check_motion(green_pos, self.last_green)
                
                self.motion_history.append(has_motion)
                # Start motion if we detect consistent movement
                if len(self.motion_history) >= 5 and sum(self.motion_history[-5:]) >= 3:
                    self.motion_started = True
        
        # Draw detected circles on frame
        display_frame = frame.copy()
        
        # Process blue circle (first pendulum)
        if blue_pos and self.motion_started:
            # Interpolate if there was a gap
            if config.interpolate_gaps and self.last_blue and self.should_interpolate('blue'):
                frame_gap = self.frame_count - self.last_detection_frame['blue']
                interpolated = self.interpolate_position(self.last_blue, blue_pos, frame_gap)
                for pos in interpolated:
                    self.blue_positions.append(pos)
                    self.blue_positions_with_time.append((pos, current_time))
            
            self.blue_positions.append(blue_pos)
            self.blue_positions_with_time.append((blue_pos, current_time))
            self.last_blue = blue_pos
            self.last_detection_frame['blue'] = self.frame_count
            cv2.circle(display_frame, blue_pos, 15, (255, 0, 0), -1)
            cv2.circle(display_frame, blue_pos, 20, (255, 255, 255), 2)
        
        # Process green circle (second pendulum - chaotic)
        if green_pos and self.motion_started:
            # Interpolate if there was a gap
            if config.interpolate_gaps and self.last_green and self.should_interpolate('green'):
                frame_gap = self.frame_count - self.last_detection_frame['green']
                interpolated = self.interpolate_position(self.last_green, green_pos, frame_gap)
                for pos in interpolated:
                    self.green_positions.append(pos)
                    self.green_positions_with_time.append((pos, current_time))
            
            self.green_positions.append(green_pos)
            self.green_positions_with_time.append((green_pos, current_time))
            self.last_green = green_pos
            self.last_detection_frame['green'] = self.frame_count
            cv2.circle(display_frame, green_pos, 15, (0, 255, 0), -1)
            cv2.circle(display_frame, green_pos, 20, (255, 255, 255), 2)
        
        # Update last positions even if not tracking yet (for motion detection)
        if blue_pos:
            self.last_blue = blue_pos
        if green_pos:
            self.last_green = green_pos
        
        return {
            'frame': display_frame,
            'blue_positions': list(self.blue_positions),
            'green_positions': list(self.green_positions),
            'motion_started': self.motion_started,
            'blue_detected': blue_pos is not None,
            'green_detected': green_pos is not None
        }

tracker = PendulumTracker()

# Routes
@api_router.get("/")
async def root():
    return {"message": "Double Pendulum Tracker API"}

@api_router.post("/config")
async def update_config(new_config: PendulumConfig):
    """Update tracking configuration"""
    global config
    config = new_config
    return {"status": "success", "config": config.model_dump()}

@api_router.get("/config")
async def get_config():
    """Get current configuration"""
    return config.model_dump()

@api_router.post("/reset")
async def reset_tracker():
    """Reset tracking state"""
    global tracker
    tracker = PendulumTracker()
    return {"status": "success", "message": "Tracker reset"}

@api_router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time tracking data"""
    await websocket.accept()
    
    camera_url = config.camera_url
    cap = None
    last_config_check = time.time()
    
    try:
        while True:
            try:
                # Check if camera URL changed every 2 seconds
                current_time = time.time()
                if current_time - last_config_check > 2:
                    if camera_url != config.camera_url:
                        logging.info(f"Camera URL changed from {camera_url} to {config.camera_url}")
                        camera_url = config.camera_url
                        if cap:
                            cap.release()
                        cap = None
                    last_config_check = current_time
                
                # Try to connect/reconnect to camera
                if cap is None or not cap.isOpened():
                    cap = cv2.VideoCapture(camera_url)
                    if not cap.isOpened():
                        await websocket.send_json({
                            'type': 'error',
                            'message': f'Cannot connect to camera at {camera_url}. Retrying...'
                        })
                        await asyncio.sleep(2)
                        continue
                
                ret, frame = cap.read()
                
                if not ret:
                    # Frame read failed, try to reconnect
                    if cap:
                        cap.release()
                    cap = None
                    await websocket.send_json({
                        'type': 'error',
                        'message': 'Frame read failed. Reconnecting...'
                    })
                    await asyncio.sleep(1)
                    continue
                
                # Process frame
                result = tracker.process_frame(frame)
                
                # Encode frame as JPEG
                _, buffer = cv2.imencode('.jpg', result['frame'], [cv2.IMWRITE_JPEG_QUALITY, 80])
                frame_base64 = base64.b64encode(buffer).decode('utf-8')
                
                # Send data to client
                await websocket.send_json({
                    'type': 'frame',
                    'frame': frame_base64,
                    'blue_positions': result['blue_positions'],
                    'green_positions': result['green_positions'],
                    'motion_started': result['motion_started'],
                    'blue_detected': result['blue_detected'],
                    'green_detected': result['green_detected'],
                    'timestamp': time.time()
                })
                
                # Control frame rate
                await asyncio.sleep(0.033)  # ~30 FPS
                
            except Exception as e:
                logging.error(f"Error in frame processing: {str(e)}")
                await websocket.send_json({
                    'type': 'error',
                    'message': f'Processing error: {str(e)}'
                })
                await asyncio.sleep(1)
                
    except WebSocketDisconnect:
        logging.info("WebSocket disconnected")
    except Exception as e:
        logging.error(f"WebSocket error: {str(e)}")
    finally:
        if cap:
            cap.release()

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()