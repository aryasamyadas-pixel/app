# Configuration Guide - Double Pendulum Chaos Tracker

## Quick Start Configuration

Your Double Pendulum Tracker now features a comprehensive settings panel that allows you to customize:
- Camera URL
- Blue circle color detection (First Pendulum)
- Green circle color detection (Second Pendulum)
- Motion detection parameters
- Path visualization settings

## How to Access Settings

1. Open the application: https://chaos-plotter.preview.emergentagent.com
2. Click the **Settings** button in the top-right corner
3. The settings panel will expand showing all configuration options

## Camera Configuration

### Changing Camera URL

**Default:** `http://192.168.29.42:8080/video`

**To change:**
1. In the Settings panel, locate "Camera Settings" section
2. Click on the Camera URL input field
3. Enter your new camera URL (e.g., `http://192.168.1.100:8080/video`)
4. Click "Apply Configuration & Reconnect"
5. The system will disconnect and reconnect to the new camera

**Supported Camera Types:**
- IP camera apps (DroidCam, IP Webcam, etc.)
- Network cameras with MJPEG/HTTP streams
- RTSP streams (format: `rtsp://username:password@ip:port/stream`)
- Local USB cameras (use index: `0`, `1`, `2`, etc.)

**Common Camera URLs:**
- DroidCam: `http://[phone-ip]:4747/video`
- IP Webcam: `http://[phone-ip]:8080/video`
- RTSP Camera: `rtsp://192.168.1.100:554/stream1`

## Color Detection Configuration

### Understanding HSV Color Space

HSV (Hue, Saturation, Value) is more robust than RGB for color detection:

- **Hue (0-179)**: The actual color (red, blue, green, etc.)
- **Saturation (0-255)**: Color intensity (0=grayscale, 255=pure color)
- **Value (0-255)**: Brightness (0=black, 255=white)

### Blue Circle (First Pendulum)

This circle represents the end of the first pendulum segment.

**Color Preset Buttons:**
- **Bright Blue**: H:100-130, S:150-255, V:100-255
- **Dark Blue**: H:100-130, S:100-255, V:50-200
- **Yellow**: H:20-30, S:100-255, V:100-255
- **Red**: H:0-10, S:100-255, V:100-255

**Manual Adjustment:**
Each HSV parameter has min/max sliders:
1. **Hue Min/Max**: Adjust to match your circle's color range
2. **Saturation Min/Max**: Higher min = more saturated colors only
3. **Value Min/Max**: Adjust for brightness/lighting conditions

**Tips:**
- Start with a preset closest to your color
- If detection is too sensitive → narrow the ranges
- If not detecting → widen the ranges
- For dim lighting → lower Value Min to 30-50
- For bright lighting → increase Value Min to 150+

### Green Circle (Second Pendulum)

This circle represents the end of the second pendulum segment (chaotic motion).

**Color Preset Buttons:**
- **Bright Green**: H:40-80, S:100-255, V:100-255
- **Dark Green**: H:40-80, S:50-255, V:30-180
- **Orange**: H:10-25, S:100-255, V:100-255
- **Purple**: H:130-160, S:50-255, V:50-255

**Same adjustment principles as Blue Circle apply**

### Real-time Testing

After adjusting HSV values:
1. Click "Apply Configuration & Reconnect"
2. Click "Start" to begin tracking
3. Hold your colored circle in front of camera
4. You should see a white outline appear around detected circles
5. If not detected, adjust ranges and try again

## Motion & Path Settings

### Motion Threshold (1-20 pixels)

**Default:** 5.0 pixels

Controls how much movement triggers motion detection:
- **Lower (1-3)**: Very sensitive, starts on slight movement
- **Medium (4-7)**: Balanced, ignores vibrations
- **Higher (8-20)**: Only triggers on significant motion

**When to adjust:**
- Exhibition vibrations → increase threshold
- Gentle pendulum motion → decrease threshold
- Camera shake → increase threshold

### Max Path Length (100-2000 points)

**Default:** 500 points

Controls how long the path trail appears:
- **Short (100-300)**: Recent motion only, faster rendering
- **Medium (400-700)**: Good balance for demonstrations
- **Long (800-2000)**: Extended trail, shows full motion history

**When to adjust:**
- For shorter demonstrations → decrease
- For long observation periods → increase
- Performance issues → decrease

## Color Combination Recommendations

### Best Color Pairs for Detection

#### Excellent Contrast (Recommended)
- **Blue + Yellow**: High contrast, easy detection
- **Blue + Orange**: Great visibility
- **Green + Orange**: Natural contrast
- **Purple + Yellow**: Excellent separation

#### Good Contrast
- **Blue + Green**: Current default, works well
- **Red + Green**: Classic combination
- **Blue + Red**: Good with proper lighting

#### Avoid
- **Blue + Purple**: Similar hues, detection overlap
- **Green + Yellow**: Can interfere in bright light
- **Red + Orange**: Too similar
- **Dark colors in dim light**: Poor detection

## Lighting Recommendations

### Optimal Lighting Setup

**Indoor Exhibition:**
- Even, diffused lighting
- No direct spotlights on circles
- Avoid shadows cast by pendulum
- White or neutral background

**Outdoor/Bright Light:**
- Increase Saturation Min to 150+
- Increase Value Min to 150+
- Use matte colored circles (no gloss)

**Dim Lighting:**
- Decrease Value Min to 30-50
- Decrease Saturation Min to 50-70
- Add supplementary lighting if possible
- Use brighter colored circles

## Troubleshooting Configuration Issues

### Problem: Circle not detected after configuration change

**Solutions:**
1. Check "System Information" panel - are HSV values correct?
2. Click a preset button to reset to known-good values
3. Verify camera is connected (check status badge)
4. Improve lighting conditions
5. Ensure circle is in camera view

### Problem: Wrong objects being detected

**Solutions:**
1. Narrow HSV ranges (increase Hue Min, decrease Hue Max)
2. Increase Saturation Min (more saturated colors only)
3. Increase Value Min (brighter colors only)
4. Remove similar-colored objects from background
5. Use more unique color combinations

### Problem: Detection flickers on/off

**Solutions:**
1. Widen HSV ranges slightly
2. Improve lighting consistency
3. Use matte circles instead of glossy
4. Avoid shadows and reflections
5. Check if camera focus is stable

### Problem: Camera won't connect

**Solutions:**
1. Verify camera URL is accessible
2. Test URL in browser: `http://[camera-ip]:port/video`
3. Check if camera app is running
4. Ensure devices are on same network
5. Try different camera URL format

## Saving Your Configuration

**Current Status:** Configuration is applied in real-time but not persisted between sessions.

**To save your settings:**
1. Note down your HSV values from "System Information" panel
2. Save camera URL
3. Record motion threshold and path length
4. On next session, re-apply these values via Settings panel

**Future Feature:** Configuration presets and persistence will be added.

## Advanced Configuration via API

For programmatic configuration or automation:

### Get Current Configuration
```bash
curl https://chaos-plotter.preview.emergentagent.com/api/config
```

### Update Configuration
```bash
curl -X POST https://chaos-plotter.preview.emergentagent.com/api/config \
  -H "Content-Type: application/json" \
  -d '{
    "camera_url": "http://192.168.29.42:8080/video",
    "blue_hsv_lower": [100, 100, 100],
    "blue_hsv_upper": [130, 255, 255],
    "green_hsv_lower": [40, 50, 50],
    "green_hsv_upper": [80, 255, 255],
    "motion_threshold": 5.0,
    "smoothing_window": 5,
    "max_gap_frames": 10,
    "max_path_length": 500,
    "interpolate_gaps": true
  }'
```

### Reset Tracker
```bash
curl -X POST https://chaos-plotter.preview.emergentagent.com/api/reset
```

## Quick Reference: HSV Ranges by Color

| Color | Hue Range | Saturation | Value | Notes |
|-------|-----------|------------|-------|-------|
| Red | 0-10, 170-180 | 100-255 | 100-255 | Wraps around at 180 |
| Orange | 10-25 | 100-255 | 100-255 | Good contrast with blue |
| Yellow | 20-35 | 100-255 | 100-255 | Very visible |
| Green | 40-80 | 50-255 | 50-255 | Wide range |
| Cyan | 85-100 | 100-255 | 100-255 | Less common |
| Blue | 100-130 | 100-255 | 100-255 | Excellent detection |
| Purple | 130-160 | 50-255 | 50-255 | Unique color |
| Magenta | 160-170 | 50-255 | 100-255 | Bright and distinct |

## Exhibition Day Checklist

Before your demonstration:

- [ ] Test camera connection with your device
- [ ] Configure camera URL in settings
- [ ] Test colored circle detection with Start button
- [ ] Adjust HSV values if needed using presets
- [ ] Set appropriate motion threshold
- [ ] Verify System Information shows correct values
- [ ] Test full pendulum swing motion
- [ ] Check path visualization appears correctly
- [ ] Note your configuration for next session

## Tips for Best Results

1. **Calibrate before exhibition**: Test with your exact setup
2. **Use preset buttons**: Start with known-good values
3. **Fine-tune incrementally**: Small adjustments are better
4. **Test thoroughly**: Verify detection before demonstrations
5. **Keep settings handy**: Write down working configuration
6. **Monitor System Info**: Real-time feedback on settings
7. **Use Reset often**: Clear paths between demonstrations

## Need Help?

1. Review troubleshooting section above
2. Check HSV Calibration Guide: `/app/HSV_CALIBRATION_GUIDE.md`
3. Read full documentation: `/app/README_DOUBLE_PENDULUM.md`
4. Test with preset buttons first
5. Verify camera accessibility independently

---

**Your configuration interface is designed to be intuitive and powerful. Experiment with the sliders and presets to find what works best for your specific setup!**
