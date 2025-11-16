/**
 * DreamViewer - Componente Three.js per rendering visivo dell'esperienza onirica.
 *
 * Utilizza React Three Fiber per creare scene immersive basate sui parametri
 * generati dal backend.
 */

import { useRef, useMemo, useEffect } from 'react'
import { Canvas, useFrame } from '@react-three/fiber'
import { EffectComposer, Bloom, Vignette } from '@react-three/postprocessing'
import * as THREE from 'three'

interface DreamViewerProps {
  visualParams: any
  currentPhase: string
  isPlaying: boolean
  progress: number // 0-1 progress through experience
}

// Particle system component
function Particles({
  params,
  phase,
  progress,
}: {
  params: any
  phase: string
  progress: number
}) {
  const pointsRef = useRef<THREE.Points>(null)
  const count = params?.count || 300

  const positions = useMemo(() => {
    const pos = new Float32Array(count * 3)
    for (let i = 0; i < count; i++) {
      pos[i * 3] = (Math.random() - 0.5) * 20
      pos[i * 3 + 1] = (Math.random() - 0.5) * 20
      pos[i * 3 + 2] = (Math.random() - 0.5) * 20
    }
    return pos
  }, [count])

  const colors = useMemo(() => {
    const col = new Float32Array(count * 3)
    const baseColor = new THREE.Color(params?.colors?.[0] || '#8b5cf6')

    for (let i = 0; i < count; i++) {
      const variation = 0.2
      col[i * 3] = baseColor.r + (Math.random() - 0.5) * variation
      col[i * 3 + 1] = baseColor.g + (Math.random() - 0.5) * variation
      col[i * 3 + 2] = baseColor.b + (Math.random() - 0.5) * variation
    }
    return col
  }, [count, params?.colors])

  useFrame((state, delta) => {
    if (!pointsRef.current) return

    const time = state.clock.getElapsedTime()
    const posArray = pointsRef.current.geometry.attributes.position
      .array as Float32Array

    // Animate particles based on movement type
    const movementType = params?.movement || 'brownian'
    const speed = params?.speed || 0.5

    for (let i = 0; i < count; i++) {
      const idx = i * 3

      switch (movementType) {
        case 'upward_drift':
          posArray[idx + 1] += speed * delta
          if (posArray[idx + 1] > 10) posArray[idx + 1] = -10
          break

        case 'brownian':
          posArray[idx] += (Math.random() - 0.5) * speed * delta
          posArray[idx + 1] += (Math.random() - 0.5) * speed * delta
          posArray[idx + 2] += (Math.random() - 0.5) * speed * delta
          break

        case 'orbital':
          const angle = time * speed + i * 0.01
          const radius = 5 + Math.sin(i) * 3
          posArray[idx] = Math.cos(angle) * radius
          posArray[idx + 2] = Math.sin(angle) * radius
          break

        case 'sine_wave':
          posArray[idx + 1] =
            Math.sin(time * speed + posArray[idx] * 0.3) *
            (params?.amplitude || 0.5)
          break

        case 'spiral_up':
          const spiralAngle = time * speed + i * 0.02
          posArray[idx] += Math.cos(spiralAngle) * 0.01
          posArray[idx + 1] += speed * delta * 0.5
          posArray[idx + 2] += Math.sin(spiralAngle) * 0.01
          if (posArray[idx + 1] > 10) posArray[idx + 1] = -10
          break

        default:
          // Default gentle float
          posArray[idx + 1] += Math.sin(time + i) * delta * 0.1
      }
    }

    pointsRef.current.geometry.attributes.position.needsUpdate = true

    // Rotate entire system slowly
    pointsRef.current.rotation.y += delta * 0.05
  })

  return (
    <points ref={pointsRef}>
      <bufferGeometry>
        <bufferAttribute
          attach="attributes-position"
          count={count}
          array={positions}
          itemSize={3}
        />
        <bufferAttribute
          attach="attributes-color"
          count={count}
          array={colors}
          itemSize={3}
        />
      </bufferGeometry>
      <pointsMaterial
        size={params?.size || 0.05}
        vertexColors
        transparent
        opacity={params?.opacity || 0.8}
        blending={THREE.AdditiveBlending}
        depthWrite={false}
      />
    </points>
  )
}

// Animated background gradient
function Background({ colors }: { colors: string[] }) {
  const meshRef = useRef<THREE.Mesh>(null)

  useFrame((state) => {
    if (!meshRef.current) return
    const time = state.clock.getElapsedTime()
    // Subtle pulsing
    meshRef.current.material.opacity = 0.3 + Math.sin(time * 0.2) * 0.1
  })

  return (
    <mesh ref={meshRef} position={[0, 0, -15]}>
      <planeGeometry args={[50, 50]} />
      <meshBasicMaterial
        color={colors[0] || '#0a0a0f'}
        transparent
        opacity={0.4}
      />
    </mesh>
  )
}

// Light orbs for ambient effect
function LightOrbs({ colors, intensity }: { colors: string[]; intensity: number }) {
  const orbsRef = useRef<THREE.Group>(null)

  useFrame((state) => {
    if (!orbsRef.current) return
    const time = state.clock.getElapsedTime()

    orbsRef.current.children.forEach((orb, i) => {
      const mesh = orb as THREE.Mesh
      // Gentle floating motion
      mesh.position.y = Math.sin(time * 0.3 + i * 2) * 2
      mesh.position.x = Math.cos(time * 0.2 + i * 1.5) * 3

      // Pulsing glow
      const scale = 1 + Math.sin(time * 0.5 + i) * 0.2
      mesh.scale.setScalar(scale * intensity)
    })
  })

  return (
    <group ref={orbsRef}>
      {colors.slice(0, 3).map((color, i) => (
        <mesh key={i} position={[(i - 1) * 4, 0, -5]}>
          <sphereGeometry args={[0.5, 16, 16]} />
          <meshBasicMaterial color={color} transparent opacity={0.3} />
        </mesh>
      ))}
    </group>
  )
}

// Camera controller for phase-based movement
function CameraController({
  phase,
  progress,
  cameraConfig,
}: {
  phase: string
  progress: number
  cameraConfig: any
}) {
  useFrame((state) => {
    const time = state.clock.getElapsedTime()

    // Phase-based camera adjustments
    switch (phase) {
      case 'decompression':
        // Gentle zoom out
        state.camera.position.z = 5 + progress * 2
        break

      case 'immersion':
        // Slow forward movement
        state.camera.position.z = 5 - progress * 3
        break

      case 'amplification':
        // Subtle breathing movement
        state.camera.position.z = 3 + Math.sin(time * 0.3) * 0.5
        break

      case 'dissolution':
        // Fade back
        state.camera.position.z = 3 + progress * 3
        break

      default:
        state.camera.position.z = 5
    }

    // Gentle camera rotation
    state.camera.rotation.z = Math.sin(time * 0.1) * 0.02
  })

  return null
}

export default function DreamViewer({
  visualParams,
  currentPhase,
  isPlaying,
  progress,
}: DreamViewerProps) {
  const colors = visualParams?.colors || ['#8b5cf6', '#06b6d4', '#f472b6']
  const intensity = visualParams?.intensity || 0.7
  const particleParams = visualParams?.particles || {}
  const postProcessing = visualParams?.postProcessing || {}

  return (
    <div className="absolute inset-0 bg-dream-darker">
      <Canvas
        camera={{ position: [0, 0, 5], fov: 75 }}
        dpr={[1, 2]}
        gl={{ antialias: true, alpha: true }}
      >
        {/* Ambient lighting */}
        <ambientLight intensity={0.2} />

        {/* Background */}
        <Background colors={colors} />

        {/* Main particle system */}
        {isPlaying && (
          <Particles params={particleParams} phase={currentPhase} progress={progress} />
        )}

        {/* Light orbs */}
        <LightOrbs colors={colors} intensity={intensity} />

        {/* Camera animation */}
        <CameraController
          phase={currentPhase}
          progress={progress}
          cameraConfig={visualParams?.camera}
        />

        {/* Post-processing effects */}
        <EffectComposer>
          <Bloom
            intensity={postProcessing?.bloom?.strength || 0.5}
            luminanceThreshold={postProcessing?.bloom?.threshold || 0.6}
            luminanceSmoothing={0.9}
          />
          <Vignette
            offset={postProcessing?.vignette?.offset || 0.5}
            darkness={postProcessing?.vignette?.darkness || 0.5}
          />
        </EffectComposer>
      </Canvas>
    </div>
  )
}
