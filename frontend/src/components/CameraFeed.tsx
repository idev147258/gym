import { useRef, useEffect, useState } from 'react'
import { PoseWebSocket, captureFrameAsJpeg, type PoseFrame } from '../lib/websocket'
import './CameraFeed.css'

interface Props {
  exercise: string
  onScoreUpdate: (score: number, phase: string) => void
  onConnectionChange: (connected: boolean) => void
}

const SKELETON_CONNECTIONS = [
  [11, 13], [13, 15], [12, 14], [14, 16], // arms
  [11, 23], [12, 24], [23, 25], [24, 26], // torso-legs
  [25, 27], [26, 28], // knees-ankles
  [11, 12], [23, 24] // shoulders-hips
]

export default function CameraFeed({ exercise, onScoreUpdate, onConnectionChange }: Props) {
  const videoRef = useRef<HTMLVideoElement>(null)
  const canvasRef = useRef<HTMLCanvasElement>(null)
  const wsRef = useRef<PoseWebSocket | null>(null)
  const frameIntervalRef = useRef<number | null>(null)
  const [error, setError] = useState('')

  useEffect(() => {
    startCamera()
    return () => stopCamera()
  }, [])

  useEffect(() => {
    if (wsRef.current) {
      wsRef.current.changeExercise(exercise)
    }
  }, [exercise])

  async function startCamera() {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: 'user' } })
      if (videoRef.current) {
        videoRef.current.srcObject = stream
        videoRef.current.onloadedmetadata = () => {
          if (videoRef.current) {
            videoRef.current.play()
            initWebSocket()
            startFrameCapture()
          }
        }
      }
    } catch (e) {
      setError(`Camera access denied: ${e}`)
      onConnectionChange(false)
    }
  }

  function stopCamera() {
    if (videoRef.current?.srcObject) {
      (videoRef.current.srcObject as MediaStream).getTracks().forEach(t => t.stop())
    }
    if (frameIntervalRef.current) clearInterval(frameIntervalRef.current)
    if (wsRef.current) wsRef.current.disconnect()
  }

  function initWebSocket() {
    wsRef.current = new PoseWebSocket('ws://localhost:8000', exercise)
    wsRef.current.connect(
      (frame) => renderFrame(frame),
      (err) => {
        setError(err)
        onConnectionChange(false)
      }
    )
    onConnectionChange(true)
  }

  function startFrameCapture() {
    frameIntervalRef.current = window.setInterval(async () => {
      if (videoRef.current && canvasRef.current && wsRef.current) {
        try {
          const jpegBase64 = await captureFrameAsJpeg(videoRef.current, canvasRef.current)
          wsRef.current.sendFrame(jpegBase64)
        } catch (e) {
          console.error('Frame capture failed:', e)
        }
      }
    }, 66) // ~15fps
  }

  function renderFrame(frame: PoseFrame) {
    const canvas = canvasRef.current
    if (!canvas || !videoRef.current) return

    const ctx = canvas.getContext('2d')
    if (!ctx) return

    canvas.width = videoRef.current.videoWidth
    canvas.height = videoRef.current.videoHeight

    // Clear and draw skeleton
    ctx.clearRect(0, 0, canvas.width, canvas.height)
    drawSkeleton(ctx, frame.landmarks, canvas.width, canvas.height)
    drawOverlay(ctx, frame, canvas.width, canvas.height)

    onScoreUpdate(frame.score, frame.phase)
  }

  function drawSkeleton(ctx: CanvasRenderingContext2D, landmarks: any[], width: number, height: number) {
    // Draw connections
    ctx.strokeStyle = '#00ff88'
    ctx.lineWidth = 2
    ctx.globalAlpha = 0.8

    for (const [i, j] of SKELETON_CONNECTIONS) {
      const p1 = landmarks[i]
      const p2 = landmarks[j]
      if (p1 && p2 && p1.visibility > 0.5 && p2.visibility > 0.5) {
        ctx.beginPath()
        ctx.moveTo(p1.x * width, p1.y * height)
        ctx.lineTo(p2.x * width, p2.y * height)
        ctx.stroke()
      }
    }

    // Draw joints
    ctx.globalAlpha = 1
    for (const lm of landmarks) {
      if (lm.visibility > 0.5) {
        const alpha = lm.visibility
        ctx.fillStyle = `rgba(0, 255, 136, ${alpha})`
        ctx.beginPath()
        ctx.arc(lm.x * width, lm.y * height, 4, 0, 2 * Math.PI)
        ctx.fill()
      }
    }
  }

  function drawOverlay(ctx: CanvasRenderingContext2D, frame: PoseFrame, width: number, height: number) {
    // Score box
    const scoreColor = frame.in_range ? '#00ff88' : '#ff4444'
    ctx.fillStyle = scoreColor
    ctx.font = 'bold 24px sans-serif'
    ctx.fillText(`Score: ${frame.score.toFixed(0)}/100`, 10, 40)

    // Phase indicator
    ctx.fillStyle = '#ffff00'
    ctx.font = '16px sans-serif'
    ctx.fillText(`Phase: ${frame.phase}`, 10, 70)

    // Angle
    if (frame.angle !== null) {
      ctx.fillStyle = '#00aaff'
      ctx.fillText(`Angle: ${frame.angle.toFixed(1)}°`, 10, 100)
    }
  }

  return (
    <div className="camera-feed">
      {error && <div className="error">{error}</div>}
      <video ref={videoRef} className="video" />
      <canvas ref={canvasRef} className="overlay" />
    </div>
  )
}
