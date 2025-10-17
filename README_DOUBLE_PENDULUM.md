# Double Pendulum Chaos Tracker

A robust real-time tracking system for double pendulum experiments that visualizes chaotic motion patterns using computer vision and web technologies.

## 🎯 Features

- **Real-time video tracking** from IP camera stream (http://192.168.29.42:8080/video)
- **Dual color detection** for blue and green circles representing pendulum segments
- **Intelligent motion detection** - starts tracking only when actual motion begins
- **Frame-drop resilient** - smooth path interpolation without straight-line artifacts
- **Chaotic path visualization** - separate plots for simple and chaotic pendulum paths
- **Live web interface** - monitor and control tracking in real-time
- **Adjustable parameters** - fine-tune HSV ranges, motion thresholds, and smoothing

## 🛠️ Technology Stack

- **Backend**: FastAPI, OpenCV, NumPy, WebSockets
- **Frontend**: React, Canvas API, Shadcn UI
- **Database**: MongoDB (for configuration storage)

## 📋 Requirements

All dependencies are already installed in the environment:
- Python 3.11+
- opencv-python==4.12.0.88
- opencv-python-headless==4.12.0.88
- websockets==15.0.1
- numpy==2.2.6
- pillow==12.0.0
- fastapi==0.110.1
- Node.js with React

## 🚀 Quick Start

### 1. Start the Application

The application is already running. Access it at:
```
https://chaos-plotter.preview.emergentagent.com
```

### 2. Using the Interface

1. **Click "Start"** to begin connecting to the camera
2. **Wait for connection** - status badge will show "Connected"
3. **Position your pendulum** with blue and green colored circles visible
4. **Begin motion** - system will automatically detect and start tracking
5. **Watch the chaos unfold** in real-time on three canvases:
   - Left: Live camera feed with detected circles
   - Center: Blue pendulum path (simple arc)
   - Right: Green pendulum chaotic path

### 3. Controls

- **Start**: Connect to camera and begin tracking
- **Pause**: Temporarily stop tracking
- **Reset**: Clear all paths and restart tracking
- **Settings**: Adjust tracking parameters

## 🎨 HSV Color Calibration

The system uses HSV color space for robust color detection under varying lighting conditions.

### Current Default Values

**Blue Circle (First Pendulum):**
- Hue: 100-130 (Blue range)
- Saturation: 100-255 (Moderately to fully saturated)
- Value: 100-255 (Medium to bright)

**Green Circle (Second Pendulum):**
- Hue: 40-80 (Green range)
- Saturation: 50-255 (Low to high saturation)
- Value: 50-255 (Dim to bright)

### How to Adjust HSV Values

If the system isn't detecting your colored circles properly:

#### Method 1: Using the API

```bash
curl -X POST https://chaos-plotter.preview.emergentagent.com/api/config \
  -H "Content-Type: application/json" \
  -d '{
    "blue_hsv_lower": [100, 100, 100],
    "blue_hsv_upper": [130, 255, 255],
    "green_hsv_lower": [40, 50, 50],
    "green_hsv_upper": [80, 255, 255],
    "motion_threshold": 5.0,
    "smoothing_window": 5,
    "max_path_length": 500,
    "interpolate_gaps": true
  }'
```

#### Method 2: Finding Your Color Values

1. Take a screenshot of your colored circle
2. Use an HSV color picker tool (online or Python script)
3. Note the H, S, V values
4. Set lower bound: H-10, S-50, V-50
5. Set upper bound: H+10, S+255, V+255

### HSV Quick Reference

| Color | Hue Range | Common Values |
|-------|-----------|---------------|
| Red | 0-10, 170-180 | [0,100,100] to [10,255,255] |
| Orange | 10-25 | [10,100,100] to [25,255,255] |
| Yellow | 25-35 | [25,100,100] to [35,255,255] |
| Green | 35-85 | [40,50,50] to [80,255,255] |
| Cyan | 85-100 | [85,100,100] to [100,255,255] |
| Blue | 100-130 | [100,100,100] to [130,255,255] |
| Purple | 130-160 | [130,50,50] to [160,255,255] |
| Magenta | 160-170 | [160,50,50] to [170,255,255] |

### Lighting Tips

- **Consistent lighting** - avoid shadows on colored circles
- **Avoid reflections** - matte colored circles work better than glossy
- **Contrast** - ensure circles stand out from background
- **Size matters** - circles should be at least 30-50 pixels in diameter

## ⚙️ Advanced Configuration

### Motion Detection Parameters

**motion_threshold** (default: 5.0)
- Minimum pixel distance to detect motion
- Lower = more sensitive
- Higher = less sensitive to vibrations
- Recommended: 3-10 pixels

**smoothing_window** (default: 5)
- Number of frames for position smoothing
- Reduces jitter in path visualization
- Recommended: 3-10 frames

**max_gap_frames** (default: 10)
- Maximum frames to interpolate when detection is lost
- Prevents artificial straight lines
- Recommended: 5-15 frames

**max_path_length** (default: 500)
- Maximum points to display in path
- Higher = longer trail
- Lower = faster visualization
- Recommended: 300-1000 points

## 🔧 Architecture Details

### Backend Processing Flow

1. **Camera Connection**: Establishes connection to IP camera stream
2. **Frame Capture**: Reads frames at ~30 FPS
3. **Color Detection**: 
   - Converts BGR to HSV color space
   - Creates masks for blue and green ranges
   - Applies morphological operations (noise reduction)
   - Finds contours and calculates centroids
4. **Motion Analysis**:
   - Compares consecutive positions
   - Detects significant motion vs. noise
   - Triggers tracking start
5. **Path Management**:
   - Stores positions with timestamps
   - Interpolates gaps when frames drop
   - Maintains path length limits
6. **WebSocket Streaming**: Sends processed data to frontend

### Frontend Visualization

1. **WebSocket Connection**: Receives real-time data from backend
2. **Canvas Rendering**:
   - Video feed with overlaid detection markers
   - Blue path canvas with simple arc visualization
   - Green path canvas with chaotic pattern
3. **Smart Scaling**: Auto-scales paths to fit canvas
4. **Gradient Effects**: Fading trails for motion visualization
5. **Real-time Stats**: Live position count and detection status

## 🐛 Troubleshooting

### Camera Connection Issues

**Problem**: "Cannot connect to camera" error
**Solutions**:
1. Verify camera is accessible: `curl http://192.168.29.42:8080/video`
2. Check if you're on the same network
3. Ensure camera app is running and streaming
4. Try accessing camera URL in browser

### Color Not Detected

**Problem**: Circles not being tracked
**Solutions**:
1. Improve lighting conditions
2. Adjust HSV ranges (see calibration section)
3. Increase circle size
4. Remove background colors similar to target colors
5. Check if circles are in camera view

### Motion Not Starting

**Problem**: Status shows "Waiting for Motion"
**Solutions**:
1. Move pendulum more vigorously
2. Lower motion_threshold value
3. Check if circles are detected (badges should appear)
4. Ensure adequate lighting

### Path Appears Broken

**Problem**: Gaps or straight lines in visualization
**Solutions**:
1. Increase max_gap_frames
2. Enable interpolate_gaps
3. Improve frame rate by reducing video resolution
4. Check CPU usage (high load affects tracking)

### WebSocket Disconnects

**Problem**: Frequent disconnections
**Solutions**:
1. Check network stability
2. Reduce frame rate
3. Lower video quality/resolution
4. Check backend logs: `tail -f /var/log/supervisor/backend.err.log`

## 📊 Performance Tips

1. **Resolution**: Lower camera resolution = faster processing
2. **Frame Rate**: 20-30 FPS is optimal for smooth tracking
3. **Path Length**: Limit to 500-1000 points for smooth rendering
4. **Lighting**: Good lighting reduces processing time
5. **CPU**: System performs best with <80% CPU usage

## 🎓 For Science Exhibition

### Setup Checklist

- [ ] Camera mounted with clear view of pendulum
- [ ] Colored circles firmly attached to pendulum
- [ ] Camera streaming at http://192.168.29.42:8080/video
- [ ] Application running and accessible
- [ ] HSV values calibrated for your colors
- [ ] Motion threshold adjusted for your setup
- [ ] Test run completed successfully

### Demo Flow

1. Open application on display monitor
2. Click Start button
3. Release pendulum
4. Watch automatic motion detection
5. Observe real-time path generation
6. Point out simple vs. chaotic patterns
7. Use Reset to start new demonstration

### Key Points to Highlight

- **Chaos Theory**: Small changes in initial conditions lead to vastly different outcomes
- **Deterministic Chaos**: System is predictable yet appears random
- **Sensitivity**: Green pendulum shows extreme sensitivity to perturbations
- **No Straight Lines**: System handles frame drops intelligently
- **Real-time Processing**: All calculations happen live using computer vision

## 📝 Code Structure

```
/app/
├── backend/
│   ├── server.py          # Main FastAPI application with tracking logic
│   └── requirements.txt   # Python dependencies
└── frontend/
    └── src/
        ├── App.js         # Main React component
        ├── App.css        # Styling
        └── components/    # UI components
```

## 🔍 Technical Implementation Highlights

### Frame Drop Handling
```python
def should_interpolate(self, color):
    frame_gap = self.frame_count - self.last_detection_frame[color]
    return frame_gap <= config.max_gap_frames and frame_gap > 1
```

### Motion Detection
```python
def check_motion(self, current_pos, last_pos):
    if last_pos is None or current_pos is None:
        return False
    distance = np.sqrt((current_pos[0] - last_pos[0])**2 + 
                      (current_pos[1] - last_pos[1])**2)
    return distance > config.motion_threshold
```

### Smooth Interpolation
```python
def interpolate_position(self, pos1, pos2, steps):
    positions = []
    for i in range(1, steps):
        t = i / steps
        x = int(pos1[0] + (pos2[0] - pos1[0]) * t)
        y = int(pos1[1] + (pos2[1] - pos1[1]) * t)
        positions.append((x, y))
    return positions
```

## 🎉 Success Criteria

Your system is working perfectly when:
- ✅ Camera feed displays smoothly
- ✅ Circles are detected with white outlines
- ✅ Motion starts automatically when pendulum swings
- ✅ Paths are smooth without straight line artifacts
- ✅ Blue path shows simple arc pattern
- ✅ Green path shows complex chaotic pattern
- ✅ System recovers gracefully from brief disconnections

## 📞 Support

If you encounter issues:
1. Check the troubleshooting section
2. Review backend logs: `tail -f /var/log/supervisor/backend.err.log`
3. Test camera accessibility
4. Verify network connection
5. Restart services: `sudo supervisorctl restart backend`

## 📜 License

This project is created for educational purposes for your science exhibition.

---

**Built with Emergent AI Platform**
*Real-time computer vision meets chaos theory* 🌀
