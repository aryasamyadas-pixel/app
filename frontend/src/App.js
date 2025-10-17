import { useState, useEffect, useRef } from "react";
import "@/App.css";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Slider } from "@/components/ui/slider";
import { Label } from "@/components/ui/label";
import { Badge } from "@/components/ui/badge";
import { toast } from "sonner";
import { Play, Pause, RotateCcw, Settings } from "lucide-react";
import axios from "axios";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const WS_URL = BACKEND_URL.replace('https://', 'wss://').replace('http://', 'ws://');
const API = `${BACKEND_URL}/api`;

function App() {
  const [isConnected, setIsConnected] = useState(false);
  const [motionStarted, setMotionStarted] = useState(false);
  const [blueDetected, setBlueDetected] = useState(false);
  const [greenDetected, setGreenDetected] = useState(false);
  const [showSettings, setShowSettings] = useState(false);
  const [isPaused, setIsPaused] = useState(false);
  
  const wsRef = useRef(null);
  const videoCanvasRef = useRef(null);
  const bluePathCanvasRef = useRef(null);
  const greenPathCanvasRef = useRef(null);
  
  const bluePositionsRef = useRef([]);
  const greenPositionsRef = useRef([]);
  
  // Configuration state
  const [config, setConfig] = useState({
    camera_url: "http://192.168.29.42:8080/video",
    motion_threshold: 5.0,
    smoothing_window: 5,
    max_path_length: 500,
    blue_hsv_lower: [100, 100, 100],
    blue_hsv_upper: [130, 255, 255],
    green_hsv_lower: [40, 50, 50],
    green_hsv_upper: [80, 255, 255]
  });

  const connectWebSocket = () => {
    if (wsRef.current?.readyState === WebSocket.OPEN) return;
    
    const ws = new WebSocket(`${WS_URL}/api/ws`);
    
    ws.onopen = () => {
      setIsConnected(true);
      toast.success("Connected to tracking system");
    };
    
    ws.onmessage = (event) => {
      if (isPaused) return;
      
      const data = JSON.parse(event.data);
      
      if (data.type === 'error') {
        toast.error(data.message);
        return;
      }
      
      if (data.type === 'frame') {
        setMotionStarted(data.motion_started);
        setBlueDetected(data.blue_detected);
        setGreenDetected(data.green_detected);
        
        // Update video canvas
        const videoCanvas = videoCanvasRef.current;
        if (videoCanvas) {
          const ctx = videoCanvas.getContext('2d');
          const img = new Image();
          img.onload = () => {
            videoCanvas.width = img.width;
            videoCanvas.height = img.height;
            ctx.drawImage(img, 0, 0);
          };
          img.src = `data:image/jpeg;base64,${data.frame}`;
        }
        
        // Update path data
        bluePositionsRef.current = data.blue_positions;
        greenPositionsRef.current = data.green_positions;
        
        // Draw paths
        drawPath(bluePathCanvasRef.current, data.blue_positions, '#3b82f6', 'Blue Pendulum Path');
        drawPath(greenPathCanvasRef.current, data.green_positions, '#10b981', 'Green Pendulum Chaotic Path');
      }
    };
    
    ws.onerror = (error) => {
      console.error('WebSocket error:', error);
      toast.error("Connection error");
    };
    
    ws.onclose = () => {
      setIsConnected(false);
      toast.info("Disconnected from tracking system");
      // Attempt to reconnect after 3 seconds
      setTimeout(() => {
        if (!isPaused) {
          connectWebSocket();
        }
      }, 3000);
    };
    
    wsRef.current = ws;
  };
  
  const drawPath = (canvas, positions, color, label) => {
    if (!canvas || positions.length === 0) return;
    
    const ctx = canvas.getContext('2d');
    canvas.width = 600;
    canvas.height = 600;
    
    // Clear canvas
    ctx.fillStyle = '#0a0a0b';
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    
    // Find bounds
    let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
    positions.forEach(([x, y]) => {
      minX = Math.min(minX, x);
      maxX = Math.max(maxX, x);
      minY = Math.min(minY, y);
      maxY = Math.max(maxY, y);
    });
    
    // Add padding
    const padding = 40;
    const scaleX = (canvas.width - 2 * padding) / (maxX - minX || 1);
    const scaleY = (canvas.height - 2 * padding) / (maxY - minY || 1);
    const scale = Math.min(scaleX, scaleY);
    
    // Calculate center offset
    const centerX = canvas.width / 2;
    const centerY = canvas.height / 2;
    const dataWidth = (maxX - minX) * scale;
    const dataHeight = (maxY - minY) * scale;
    const offsetX = centerX - dataWidth / 2 - minX * scale;
    const offsetY = centerY - dataHeight / 2 - minY * scale;
    
    // Draw grid
    ctx.strokeStyle = '#1a1a1b';
    ctx.lineWidth = 1;
    for (let i = 0; i <= 10; i++) {
      const x = (canvas.width / 10) * i;
      const y = (canvas.height / 10) * i;
      ctx.beginPath();
      ctx.moveTo(x, 0);
      ctx.lineTo(x, canvas.height);
      ctx.stroke();
      ctx.beginPath();
      ctx.moveTo(0, y);
      ctx.lineTo(canvas.width, y);
      ctx.stroke();
    }
    
    // Draw path with gradient
    for (let i = 1; i < positions.length; i++) {
      const [x1, y1] = positions[i - 1];
      const [x2, y2] = positions[i];
      
      const alpha = i / positions.length;
      ctx.strokeStyle = `${color}${Math.floor(alpha * 255).toString(16).padStart(2, '0')}`;
      ctx.lineWidth = 2 + alpha * 2;
      
      ctx.beginPath();
      ctx.moveTo(x1 * scale + offsetX, y1 * scale + offsetY);
      ctx.lineTo(x2 * scale + offsetX, y2 * scale + offsetY);
      ctx.stroke();
    }
    
    // Draw current position
    if (positions.length > 0) {
      const [lastX, lastY] = positions[positions.length - 1];
      ctx.fillStyle = color;
      ctx.beginPath();
      ctx.arc(lastX * scale + offsetX, lastY * scale + offsetY, 8, 0, Math.PI * 2);
      ctx.fill();
      
      // Glow effect
      ctx.shadowBlur = 20;
      ctx.shadowColor = color;
      ctx.beginPath();
      ctx.arc(lastX * scale + offsetX, lastY * scale + offsetY, 6, 0, Math.PI * 2);
      ctx.fill();
      ctx.shadowBlur = 0;
    }
    
    // Draw label
    ctx.fillStyle = '#ffffff';
    ctx.font = '14px Inter, sans-serif';
    ctx.fillText(label, 10, 20);
    ctx.fillText(`Points: ${positions.length}`, 10, 40);
  };
  
  const handleStart = () => {
    setIsPaused(false);
    connectWebSocket();
  };
  
  const handlePause = () => {
    setIsPaused(true);
    if (wsRef.current) {
      wsRef.current.close();
    }
  };
  
  const handleReset = async () => {
    try {
      await axios.post(`${API}/reset`);
      bluePositionsRef.current = [];
      greenPositionsRef.current = [];
      setMotionStarted(false);
      
      // Clear canvases
      [bluePathCanvasRef.current, greenPathCanvasRef.current].forEach(canvas => {
        if (canvas) {
          const ctx = canvas.getContext('2d');
          ctx.fillStyle = '#0a0a0b';
          ctx.fillRect(0, 0, canvas.width, canvas.height);
        }
      });
      
      toast.success("Tracker reset successfully");
    } catch (error) {
      toast.error("Failed to reset tracker");
    }
  };
  
  const updateConfig = async () => {
    try {
      await axios.post(`${API}/config`, config);
      toast.success("Configuration updated - reconnecting...");
      
      // If camera URL changed, reconnect
      if (isConnected) {
        handlePause();
        setTimeout(() => {
          handleStart();
        }, 1000);
      }
    } catch (error) {
      toast.error("Failed to update configuration");
    }
  };
  
  const loadConfig = async () => {
    try {
      const response = await axios.get(`${API}/config`);
      setConfig(response.data);
    } catch (error) {
      console.error("Failed to load config:", error);
    }
  };
  
  useEffect(() => {
    loadConfig();
    return () => {
      if (wsRef.current) {
        wsRef.current.close();
      }
    };
  }, []);

  return (
    <div className="app-container">
      <div className="header-section">
        <div className="header-content">
          <h1 className="main-title" data-testid="main-title">Double Pendulum Chaos Tracker</h1>
          <p className="subtitle">Real-time motion tracking and chaotic path visualization</p>
        </div>
        
        <div className="controls-panel">
          <div className="status-badges">
            <Badge 
              variant={isConnected ? "default" : "secondary"} 
              className="status-badge"
              data-testid="connection-status"
            >
              {isConnected ? "Connected" : "Disconnected"}
            </Badge>
            <Badge 
              variant={motionStarted ? "default" : "outline"} 
              className="motion-badge"
              data-testid="motion-status"
            >
              {motionStarted ? "Motion Active" : "Waiting for Motion"}
            </Badge>
            {blueDetected && (
              <Badge className="blue-badge" data-testid="blue-detected">Blue Detected</Badge>
            )}
            {greenDetected && (
              <Badge className="green-badge" data-testid="green-detected">Green Detected</Badge>
            )}
          </div>
          
          <div className="control-buttons">
            <Button 
              onClick={handleStart} 
              disabled={isConnected && !isPaused}
              data-testid="start-button"
              className="control-btn start-btn"
            >
              <Play className="w-4 h-4 mr-2" />
              Start
            </Button>
            <Button 
              onClick={handlePause} 
              disabled={!isConnected}
              variant="outline"
              data-testid="pause-button"
              className="control-btn"
            >
              <Pause className="w-4 h-4 mr-2" />
              Pause
            </Button>
            <Button 
              onClick={handleReset}
              variant="outline"
              data-testid="reset-button"
              className="control-btn"
            >
              <RotateCcw className="w-4 h-4 mr-2" />
              Reset
            </Button>
            <Button 
              onClick={() => setShowSettings(!showSettings)}
              variant="outline"
              data-testid="settings-button"
              className="control-btn"
            >
              <Settings className="w-4 h-4 mr-2" />
              Settings
            </Button>
          </div>
        </div>
      </div>
      
      {showSettings && (
        <Card className="settings-card" data-testid="settings-panel">
          <CardHeader>
            <CardTitle>Tracking Configuration</CardTitle>
          </CardHeader>
          <CardContent className="settings-grid">
            <div className="setting-item">
              <Label>Motion Threshold: {config.motion_threshold}px</Label>
              <Slider
                value={[config.motion_threshold]}
                onValueChange={([val]) => setConfig({...config, motion_threshold: val})}
                min={1}
                max={20}
                step={0.5}
                data-testid="motion-threshold-slider"
              />
            </div>
            <div className="setting-item">
              <Label>Max Path Length: {config.max_path_length}</Label>
              <Slider
                value={[config.max_path_length]}
                onValueChange={([val]) => setConfig({...config, max_path_length: val})}
                min={100}
                max={2000}
                step={50}
                data-testid="path-length-slider"
              />
            </div>
            <Button onClick={updateConfig} className="mt-4" data-testid="apply-config-button">
              Apply Configuration
            </Button>
          </CardContent>
        </Card>
      )}
      
      <div className="visualization-grid">
        <Card className="video-card" data-testid="video-feed-card">
          <CardHeader>
            <CardTitle>Live Camera Feed</CardTitle>
          </CardHeader>
          <CardContent>
            <canvas 
              ref={videoCanvasRef} 
              className="display-canvas"
              data-testid="video-canvas"
            />
          </CardContent>
        </Card>
        
        <Card className="path-card" data-testid="blue-path-card">
          <CardHeader>
            <CardTitle className="path-title blue-title">Blue Pendulum Path</CardTitle>
          </CardHeader>
          <CardContent>
            <canvas 
              ref={bluePathCanvasRef} 
              className="path-canvas"
              data-testid="blue-path-canvas"
            />
          </CardContent>
        </Card>
        
        <Card className="path-card" data-testid="green-path-card">
          <CardHeader>
            <CardTitle className="path-title green-title">Green Pendulum Chaotic Path</CardTitle>
          </CardHeader>
          <CardContent>
            <canvas 
              ref={greenPathCanvasRef} 
              className="path-canvas"
              data-testid="green-path-canvas"
            />
          </CardContent>
        </Card>
      </div>
      
      <div className="info-section">
        <Card className="info-card" data-testid="info-card">
          <CardHeader>
            <CardTitle>System Information</CardTitle>
          </CardHeader>
          <CardContent className="info-content">
            <div className="info-item">
              <span className="info-label">Camera URL:</span>
              <span className="info-value">http://192.168.29.42:8080/video</span>
            </div>
            <div className="info-item">
              <span className="info-label">Blue Circle HSV:</span>
              <span className="info-value">H:100-130, S:100-255, V:100-255</span>
            </div>
            <div className="info-item">
              <span className="info-label">Green Circle HSV:</span>
              <span className="info-value">H:40-80, S:50-255, V:50-255</span>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}

export default App;