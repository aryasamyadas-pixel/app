# HSV Color Calibration Guide for Double Pendulum Tracker

## Quick HSV Color Picker Script

Save this as `find_hsv_values.py` and run it to find the perfect HSV values for your colored circles:

```python
#!/usr/bin/env python3
\"\"\"
HSV Color Picker Tool
Helps you find the perfect HSV ranges for your colored circles
\"\"\"

import cv2
import numpy as np

CAMERA_URL = \"http://192.168.29.42:8080/video\"

def nothing(x):
    pass

def main():
    # Create window
    cv2.namedWindow('HSV Color Picker')
    
    # Create trackbars
    cv2.createTrackbar('H_min', 'HSV Color Picker', 0, 179, nothing)
    cv2.createTrackbar('H_max', 'HSV Color Picker', 179, 179, nothing)
    cv2.createTrackbar('S_min', 'HSV Color Picker', 0, 255, nothing)
    cv2.createTrackbar('S_max', 'HSV Color Picker', 255, 255, nothing)
    cv2.createTrackbar('V_min', 'HSV Color Picker', 0, 255, nothing)
    cv2.createTrackbar('V_max', 'HSV Color Picker', 255, 255, nothing)
    
    # Connect to camera
    cap = cv2.VideoCapture(CAMERA_URL)
    
    if not cap.isOpened():
        print(\"Cannot connect to camera!\")
        return
    
    print(\"\\n\" + \"=\"*70)
    print(\"HSV Color Picker Tool\")
    print(\"=\"*70)
    print(\"Instructions:\")
    print(\"1. Adjust the trackbars to isolate your colored circle\")
    print(\"2. The mask window shows what will be detected (white areas)\")
    print(\"3. Try to get only your target circle as white, rest as black\")
    print(\"4. Press 'c' to copy the current values to clipboard\")
    print(\"5. Press 'q' to quit\")
    print(\"=\"*70 + \"\\n\")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Get trackbar positions
        h_min = cv2.getTrackbarPos('H_min', 'HSV Color Picker')
        h_max = cv2.getTrackbarPos('H_max', 'HSV Color Picker')
        s_min = cv2.getTrackbarPos('S_min', 'HSV Color Picker')
        s_max = cv2.getTrackbarPos('S_max', 'HSV Color Picker')
        v_min = cv2.getTrackbarPos('V_min', 'HSV Color Picker')
        v_max = cv2.getTrackbarPos('V_max', 'HSV Color Picker')
        
        # Convert to HSV
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        
        # Create mask
        lower = np.array([h_min, s_min, v_min])
        upper = np.array([h_max, s_max, v_max])
        mask = cv2.inRange(hsv, lower, upper)
        
        # Apply mask
        result = cv2.bitwise_and(frame, frame, mask=mask)
        
        # Add text overlay with current values
        text = f\"HSV: [{h_min}, {s_min}, {v_min}] to [{h_max}, {s_max}, {v_max}]\"
        cv2.putText(frame, text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
        # Stack images
        display = np.hstack([frame, cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR), result])
        
        # Resize for display
        display = cv2.resize(display, (1920, 640))
        
        cv2.imshow('HSV Color Picker', display)
        
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('c'):
            print(f\"\\nCurrent HSV Range:\")
            print(f\"Lower: [{h_min}, {s_min}, {v_min}]\")
            print(f\"Upper: [{h_max}, {s_max}, {v_max}]\")
            print(f\"\\nFor Python code:\")
            print(f\"HSV_LOWER = np.array([{h_min}, {s_min}, {v_min}])\")
            print(f\"HSV_UPPER = np.array([{h_max}, {s_max}, {v_max}])\")
            print(f\"\\nFor API configuration:\")
            print(f'\"hsv_lower\": [{h_min}, {s_min}, {v_min}],')
            print(f'\"hsv_upper\": [{h_max}, {s_max}, {v_max}]')
            print()
    
    cap.release()
    cv2.destroyAllWindows()

if __name__ == \"__main__\":
    main()
```

## Common Color HSV Ranges

### Pre-calibrated Values for Common Colors

#### Bright Blue (like electrical tape)
```python
BLUE_HSV_LOWER = np.array([100, 150, 100])
BLUE_HSV_UPPER = np.array([130, 255, 255])
```

#### Dark Blue
```python
BLUE_HSV_LOWER = np.array([100, 100, 50])
BLUE_HSV_UPPER = np.array([130, 255, 200])
```

#### Bright Green (lime/neon)
```python
GREEN_HSV_LOWER = np.array([40, 100, 100])
GREEN_HSV_UPPER = np.array([80, 255, 255])
```

#### Dark Green
```python
GREEN_HSV_LOWER = np.array([40, 50, 30])
GREEN_HSV_UPPER = np.array([80, 255, 180])
```

#### Yellow
```python
YELLOW_HSV_LOWER = np.array([20, 100, 100])
YELLOW_HSV_UPPER = np.array([30, 255, 255])
```

#### Red (requires two ranges due to HSV wrap-around)
```python
# Range 1 (lower red)
RED_HSV_LOWER_1 = np.array([0, 100, 100])
RED_HSV_UPPER_1 = np.array([10, 255, 255])

# Range 2 (upper red)
RED_HSV_LOWER_2 = np.array([170, 100, 100])
RED_HSV_UPPER_2 = np.array([180, 255, 255])
```

#### Orange
```python
ORANGE_HSV_LOWER = np.array([10, 100, 100])
ORANGE_HSV_UPPER = np.array([25, 255, 255])
```

#### Pink/Magenta
```python
PINK_HSV_LOWER = np.array([140, 50, 100])
PINK_HSV_UPPER = np.array([170, 255, 255])
```

#### Purple
```python
PURPLE_HSV_LOWER = np.array([130, 50, 50])
PURPLE_HSV_UPPER = np.array([160, 255, 255])
```

## Lighting Conditions Impact

### Outdoor Sunlight
- Increase S_min (saturation) to 150-200
- Increase V_min (brightness) to 150-200
- Colors appear washed out, need stricter filtering

### Indoor Fluorescent
- Use moderate ranges (default values work well)
- S_min: 100, V_min: 100

### Indoor Incandescent/Warm LED
- Decrease H_min by 5-10 for blue/green (colors shift warmer)
- S_min: 80-100, V_min: 80-100

### Dim Lighting
- Decrease V_min to 30-50
- Decrease S_min to 50-70
- May get more false positives - increase MIN_CIRCLE_AREA

## Troubleshooting Detection Issues

### Problem: Circle not detected at all

**Solutions:**
1. Run the HSV Color Picker tool to find exact values
2. Lower the S_min and V_min values
3. Widen the H_min to H_max range
4. Check if MIN_CIRCLE_AREA is too high (lower it)
5. Ensure adequate lighting

**Quick Test:**
```python
# Very permissive blue detection
BLUE_HSV_LOWER = np.array([90, 50, 50])
BLUE_HSV_UPPER = np.array([140, 255, 255])
```

### Problem: Too many false detections

**Solutions:**
1. Narrow the HSV ranges
2. Increase S_min and V_min
3. Increase MIN_CIRCLE_AREA
4. Remove similar colored objects from background
5. Use more saturated/brighter colored circles

**Stricter Detection:**
```python
# Very strict blue detection
BLUE_HSV_LOWER = np.array([110, 150, 150])
BLUE_HSV_UPPER = np.array([120, 255, 255])
```

### Problem: Detection flickers on/off

**Solutions:**
1. Improve lighting consistency
2. Widen HSV ranges slightly
3. Increase smoothing window
4. Check for shadows or reflections
5. Use matte colored circles instead of glossy

### Problem: Wrong object detected

**Solutions:**
1. Narrow HSV ranges to be more specific
2. Increase MIN_CIRCLE_AREA if target circle is large
3. Remove background objects with similar colors
4. Use more unique color combinations

## Best Practices for Exhibition Setup

### 1. Choose Your Colors Wisely

**Recommended Color Pairs:**
- Blue + Yellow (high contrast, easy to detect)
- Green + Orange (natural contrast)
- Blue + Green (current setup, works well)

**Avoid:**
- Red + Blue (red detection is tricky in HSV)
- Similar hues (blue + purple)
- White + any light color
- Black + any dark color

### 2. Circle Material

**Best:**
- Matte colored paper/cardboard
- Colored electrical tape
- Painted circles (matte finish)

**Avoid:**
- Shiny/glossy materials (reflections cause detection issues)
- Transparent materials
- Textured materials with multiple colors

### 3. Size Matters

**Optimal circle diameter:** 3-6 cm

**Too small (<2cm):**
- May not meet MIN_CIRCLE_AREA threshold
- Harder to detect at distance
- More sensitive to motion blur

**Too large (>8cm):**
- May only detect part of circle
- Slower processing
- Takes up too much of frame

### 4. Camera Positioning

**Optimal setup:**
- Distance: 1-2 meters from pendulum
- Angle: Perpendicular to pendulum swing plane
- Height: At midpoint of pendulum swing
- Stability: Mount camera securely (no movement)

**Ensure:**
- Entire pendulum motion stays in frame
- No strong backlight (don't point at windows)
- Even lighting across entire frame
- No shadows cast by pendulum or mounts

### 5. Background

**Ideal background:**
- Solid color different from your circles
- Neutral colors (gray, beige, white)
- Matte finish (no shine)
- Well-lit and uniform

**Avoid:**
- Patterns or textures
- Colors similar to your target circles
- High contrast areas (bright spots + dark spots)
- Reflective surfaces

## Testing Your Setup

### Step-by-Step Testing Procedure

1. **Static Test**: Hold colored circle in front of camera
   - Should be detected immediately
   - White outline should appear around it
   - If not detected, adjust HSV values

2. **Motion Test**: Move circle slowly across frame
   - Detection should remain stable
   - No flickering
   - Smooth tracking

3. **Speed Test**: Move circle quickly
   - Should handle fast motion
   - Path interpolation should work
   - No broken lines

4. **Occlusion Test**: Briefly hide circle behind hand
   - Should resume tracking when visible again
   - Gap should be interpolated smoothly
   - No straight lines connecting gap

5. **Full Pendulum Test**: Release actual pendulum
   - Motion should trigger automatically
   - Paths should appear smooth
   - Both circles tracked simultaneously

## Advanced: Dynamic HSV Adjustment

For variable lighting conditions, you can implement adaptive HSV:

```python
def auto_adjust_hsv(frame, initial_lower, initial_upper):
    \"\"\"
    Automatically adjust HSV ranges based on frame brightness
    \"\"\"
    # Calculate average brightness
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    avg_brightness = np.mean(gray)
    
    # Adjust V_min based on brightness
    brightness_factor = avg_brightness / 128.0  # Normalize to ~1.0
    
    adjusted_lower = initial_lower.copy()
    adjusted_upper = initial_upper.copy()
    
    if brightness_factor < 0.7:  # Dim lighting
        adjusted_lower[2] = max(30, int(initial_lower[2] * 0.7))
    elif brightness_factor > 1.3:  # Bright lighting
        adjusted_lower[2] = min(200, int(initial_lower[2] * 1.3))
    
    return adjusted_lower, adjusted_upper
```

## Quick Reference Card

Print this and keep it at your exhibition:

```
╔══════════════════════════════════════════════════════════════╗
║            DOUBLE PENDULUM TRACKER - QUICK REF              ║
╠══════════════════════════════════════════════════════════════╣
║                                                              ║
║  HSV RANGES:                                                ║
║  ───────────                                                ║
║  Blue:  H:100-130  S:100-255  V:100-255                    ║
║  Green: H:40-80    S:50-255   V:50-255                     ║
║                                                              ║
║  TROUBLESHOOTING:                                           ║
║  ────────────────                                           ║
║  Not detected?      → Lower S_min and V_min                ║
║  Too many detections? → Increase S_min and V_min          ║
║  Flickering?        → Improve lighting, widen HSV range    ║
║                                                              ║
║  CONTROLS:                                                  ║
║  ─────────                                                  ║
║  Start  - Begin tracking                                    ║
║  Pause  - Temporarily stop                                  ║
║  Reset  - Clear all paths                                   ║
║                                                              ║
║  CAMERA: http://192.168.29.42:8080/video                   ║
║                                                              ║
╚══════════════════════════════════════════════════════════════╝
```

## Support Scripts

### Test Camera Connection
```bash
# Test if camera is accessible
curl -I http://192.168.29.42:8080/video
```

### Check Python Dependencies
```bash
python3 -c \"import cv2; import numpy; print('All dependencies OK')\"
```

### Quick HSV Test
```python
import cv2
import numpy as np

# Test detection with your values
cap = cv2.VideoCapture(\"http://192.168.29.42:8080/video\")
ret, frame = cap.read()

if ret:
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    lower = np.array([100, 100, 100])  # Your blue lower
    upper = np.array([130, 255, 255])  # Your blue upper
    mask = cv2.inRange(hsv, lower, upper)
    
    cv2.imshow('Mask', mask)
    cv2.imshow('Frame', frame)
    cv2.waitKey(0)

cap.release()
cv2.destroyAllWindows()
```

---

**Remember:** The perfect HSV values depend on YOUR specific setup, lighting, and colored circles. Use the HSV Color Picker tool to find what works best for your exhibition!
