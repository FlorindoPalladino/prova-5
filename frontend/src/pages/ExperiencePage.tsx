/**
 * ExperiencePage - Pagina di riproduzione esperienza onirica.
 *
 * Integra il viewer Three.js e l'engine audio binaurale per
 * creare l'esperienza immersiva completa.
 */

import { useEffect, useRef, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'
import { Play, Pause, X, Volume2, VolumeX, Maximize, Info } from 'lucide-react'
import { dreamsApi } from '../services/api'
import DreamViewer from '../components/DreamViewer'
import { AudioEngine } from '../utils/AudioEngine'

export default function ExperiencePage() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()

  const [payload, setPayload] = useState<any>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const [isPlaying, setIsPlaying] = useState(false)
  const [currentPhase, setCurrentPhase] = useState('idle')
  const [progress, setProgress] = useState(0)
  const [elapsedTime, setElapsedTime] = useState(0)
  const [isMuted, setIsMuted] = useState(false)
  const [showInfo, setShowInfo] = useState(false)
  const [showControls, setShowControls] = useState(true)
  const [isFullscreen, setIsFullscreen] = useState(false)

  const audioEngineRef = useRef<AudioEngine | null>(null)
  const timerRef = useRef<NodeJS.Timeout | null>(null)
  const containerRef = useRef<HTMLDivElement>(null)
  const hideControlsTimerRef = useRef<NodeJS.Timeout | null>(null)

  // Load experience payload
  useEffect(() => {
    const loadPayload = async () => {
      try {
        const data = await dreamsApi.getPayload(Number(id))
        setPayload(data)
      } catch (err: any) {
        setError(err.response?.data?.detail || "Errore caricamento esperienza")
      } finally {
        setLoading(false)
      }
    }

    if (id) loadPayload()
  }, [id])

  // Initialize audio engine
  useEffect(() => {
    if (payload?.audio) {
      audioEngineRef.current = new AudioEngine()
    }

    return () => {
      if (audioEngineRef.current) {
        audioEngineRef.current.dispose()
      }
      if (timerRef.current) {
        clearInterval(timerRef.current)
      }
    }
  }, [payload])

  // Auto-hide controls
  useEffect(() => {
    if (isPlaying) {
      hideControlsTimerRef.current = setTimeout(() => {
        setShowControls(false)
      }, 3000)
    }

    return () => {
      if (hideControlsTimerRef.current) {
        clearTimeout(hideControlsTimerRef.current)
      }
    }
  }, [isPlaying, showControls])

  const handleMouseMove = () => {
    setShowControls(true)
    if (hideControlsTimerRef.current) {
      clearTimeout(hideControlsTimerRef.current)
    }
    if (isPlaying) {
      hideControlsTimerRef.current = setTimeout(() => {
        setShowControls(false)
      }, 3000)
    }
  }

  const startExperience = async () => {
    if (!payload || !audioEngineRef.current) return

    try {
      // Initialize and start audio
      await audioEngineRef.current.initialize(payload.audio)
      await audioEngineRef.current.start()

      setIsPlaying(true)
      setCurrentPhase('decompression')

      // Start progress timer
      const durationMs = payload.metadata.duration_ms
      const startTime = Date.now()

      timerRef.current = setInterval(() => {
        const elapsed = Date.now() - startTime
        const newProgress = Math.min(elapsed / durationMs, 1)
        setProgress(newProgress)
        setElapsedTime(elapsed / 1000)

        // Update phase based on progress
        updatePhase(newProgress, payload.phases)

        // End experience
        if (newProgress >= 1) {
          stopExperience()
        }
      }, 100)
    } catch (err) {
      console.error('Error starting experience:', err)
      setError('Errore avvio audio. Assicurati di usare cuffie.')
    }
  }

  const stopExperience = async () => {
    if (audioEngineRef.current) {
      await audioEngineRef.current.stop()
    }

    if (timerRef.current) {
      clearInterval(timerRef.current)
    }

    setIsPlaying(false)
    setCurrentPhase('idle')
    setProgress(0)
    setElapsedTime(0)
  }

  const updatePhase = (progressValue: number, phases: any) => {
    if (!phases) return

    let newPhase = 'decompression'

    if (progressValue >= phases.dissolution?.start || progressValue > 0.85) {
      newPhase = 'dissolution'
    } else if (progressValue >= phases.amplification?.start || progressValue > 0.55) {
      newPhase = 'amplification'
    } else if (progressValue >= phases.immersion?.start || progressValue > 0.2) {
      newPhase = 'immersion'
    }

    if (newPhase !== currentPhase) {
      setCurrentPhase(newPhase)
      if (audioEngineRef.current) {
        audioEngineRef.current.setPhase(newPhase)
      }
    }
  }

  const toggleMute = () => {
    if (audioEngineRef.current) {
      audioEngineRef.current.setMasterVolume(isMuted ? 0.8 : 0)
      setIsMuted(!isMuted)
    }
  }

  const toggleFullscreen = () => {
    if (!document.fullscreenElement && containerRef.current) {
      containerRef.current.requestFullscreen()
      setIsFullscreen(true)
    } else {
      document.exitFullscreen()
      setIsFullscreen(false)
    }
  }

  const formatTime = (seconds: number) => {
    const mins = Math.floor(seconds / 60)
    const secs = Math.floor(seconds % 60)
    return `${mins}:${secs.toString().padStart(2, '0')}`
  }

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-dream-darker">
        <div className="text-center">
          <div className="w-16 h-16 border-4 border-dream-primary/30 border-t-dream-primary rounded-full animate-spin mx-auto mb-4" />
          <p className="text-white/60">Caricamento esperienza...</p>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-dream-darker">
        <div className="card max-w-md text-center">
          <p className="text-red-400 mb-4">{error}</p>
          <button onClick={() => navigate('/dashboard')} className="btn-primary">
            Torna ai sogni
          </button>
        </div>
      </div>
    )
  }

  return (
    <div
      ref={containerRef}
      className="relative min-h-screen bg-dream-darker overflow-hidden cursor-none"
      onMouseMove={handleMouseMove}
    >
      {/* Dream Viewer (Three.js) */}
      {payload && (
        <DreamViewer
          visualParams={payload.visuals}
          currentPhase={currentPhase}
          isPlaying={isPlaying}
          progress={progress}
        />
      )}

      {/* Overlay UI */}
      <AnimatePresence>
        {showControls && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="absolute inset-0 z-10 pointer-events-none"
          >
            {/* Top bar */}
            <div className="absolute top-0 left-0 right-0 p-6 flex items-center justify-between pointer-events-auto">
              <button
                onClick={() => navigate('/dashboard')}
                className="p-2 rounded-full bg-black/50 hover:bg-black/70 transition-colors"
              >
                <X className="w-5 h-5" />
              </button>

              <div className="flex items-center gap-3">
                <button
                  onClick={() => setShowInfo(!showInfo)}
                  className="p-2 rounded-full bg-black/50 hover:bg-black/70 transition-colors"
                >
                  <Info className="w-5 h-5" />
                </button>
                <button
                  onClick={toggleFullscreen}
                  className="p-2 rounded-full bg-black/50 hover:bg-black/70 transition-colors"
                >
                  <Maximize className="w-5 h-5" />
                </button>
              </div>
            </div>

            {/* Info panel */}
            {showInfo && (
              <div className="absolute top-20 right-6 p-4 bg-black/70 rounded-lg backdrop-blur-sm pointer-events-auto max-w-sm">
                <h4 className="font-medium mb-2">Informazioni</h4>
                <p className="text-sm text-white/70 mb-2">
                  Categoria: {payload?.metadata?.category}
                </p>
                <p className="text-sm text-white/70 mb-2">
                  Fase attuale: {currentPhase}
                </p>
                <p className="text-sm text-white/70">
                  Usa cuffie per l'effetto binaurale ottimale.
                </p>
              </div>
            )}

            {/* Bottom controls */}
            <div className="absolute bottom-0 left-0 right-0 p-6 pointer-events-auto">
              {/* Progress bar */}
              <div className="mb-4">
                <div className="h-1 bg-white/10 rounded-full overflow-hidden">
                  <div
                    className="h-full bg-dream-primary transition-all duration-100"
                    style={{ width: `${progress * 100}%` }}
                  />
                </div>
                <div className="flex justify-between text-xs text-white/50 mt-1">
                  <span>{formatTime(elapsedTime)}</span>
                  <span>
                    {formatTime((payload?.metadata?.duration_ms || 0) / 1000)}
                  </span>
                </div>
              </div>

              {/* Control buttons */}
              <div className="flex items-center justify-center gap-4">
                <button
                  onClick={toggleMute}
                  className="p-3 rounded-full bg-black/50 hover:bg-black/70 transition-colors"
                >
                  {isMuted ? (
                    <VolumeX className="w-5 h-5" />
                  ) : (
                    <Volume2 className="w-5 h-5" />
                  )}
                </button>

                <button
                  onClick={isPlaying ? stopExperience : startExperience}
                  className="p-6 rounded-full bg-dream-primary hover:bg-dream-primary/80 transition-colors"
                >
                  {isPlaying ? (
                    <Pause className="w-8 h-8" />
                  ) : (
                    <Play className="w-8 h-8" />
                  )}
                </button>

                <div className="w-11" /> {/* Spacer for balance */}
              </div>

              {!isPlaying && (
                <p className="text-center text-sm text-white/50 mt-4">
                  Premi play e usa le cuffie per un'esperienza ottimale
                </p>
              )}
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Phase indicator (always visible when playing) */}
      {isPlaying && (
        <div className="absolute top-1/2 left-1/2 transform -translate-x-1/2 -translate-y-1/2 pointer-events-none">
          <AnimatePresence mode="wait">
            <motion.div
              key={currentPhase}
              initial={{ opacity: 0, scale: 0.8 }}
              animate={{ opacity: 0.3, scale: 1 }}
              exit={{ opacity: 0, scale: 1.2 }}
              transition={{ duration: 1 }}
              className="text-4xl font-light text-white/20 text-center"
            >
              {currentPhase === 'decompression' && 'Respira...'}
              {currentPhase === 'immersion' && 'Lasciati andare...'}
              {currentPhase === 'amplification' && 'Sogna...'}
              {currentPhase === 'dissolution' && 'Porta con te...'}
            </motion.div>
          </AnimatePresence>
        </div>
      )}
    </div>
  )
}
