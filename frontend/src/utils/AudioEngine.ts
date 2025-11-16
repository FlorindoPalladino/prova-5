/**
 * AudioEngine - Motore audio per frequenze binaurali e soundscapes.
 *
 * Utilizza Web Audio API / Tone.js per generare:
 * - Battiti binaurali (frequenze Theta/Alpha)
 * - Layer ambientali
 * - Transizioni tra fasi
 */

import * as Tone from 'tone'

interface AudioParams {
  binaural?: {
    enabled: boolean
    carrier: { frequency: number; volume: number }
    beat: { frequency: number }
    leftEar: { frequency: number }
    rightEar: { frequency: number }
  }
  layers?: any[]
  master?: { volume: number }
  settings?: {
    fadeInSeconds: number
    fadeOutSeconds: number
    duration: number
  }
}

export class AudioEngine {
  private leftOscillator: Tone.Oscillator | null = null
  private rightOscillator: Tone.Oscillator | null = null
  private leftPanner: Tone.Panner | null = null
  private rightPanner: Tone.Panner | null = null
  private masterGain: Tone.Gain | null = null
  private padSynth: Tone.PolySynth | null = null
  private noiseSynth: Tone.Noise | null = null
  private noiseFilter: Tone.Filter | null = null
  private reverb: Tone.Reverb | null = null
  private isInitialized = false
  private isPlaying = false
  private fadeInTime: number = 3
  private fadeOutTime: number = 5
  private currentPhase: string = 'idle'

  async initialize(audioParams: AudioParams): Promise<void> {
    if (this.isInitialized) return

    // Start Tone.js context (requires user interaction)
    await Tone.start()

    // Settings
    this.fadeInTime = audioParams.settings?.fadeInSeconds || 3
    this.fadeOutTime = audioParams.settings?.fadeOutSeconds || 5

    // Master gain
    this.masterGain = new Tone.Gain(0).toDestination()

    // Reverb
    this.reverb = new Tone.Reverb({
      decay: 4,
      wet: 0.3,
    }).connect(this.masterGain)

    // Setup binaural beats
    if (audioParams.binaural?.enabled) {
      this.setupBinauralBeats(audioParams.binaural)
    }

    // Setup pad synth for ambient layers
    this.setupPadSynth()

    // Setup noise generator
    this.setupNoise()

    this.isInitialized = true
  }

  private setupBinauralBeats(binauralConfig: any): void {
    const baseFreq = binauralConfig.carrier.frequency || 200
    const beatFreq = binauralConfig.beat.frequency || 6

    // Left ear oscillator
    this.leftPanner = new Tone.Panner(-1) // Full left
    this.leftOscillator = new Tone.Oscillator({
      frequency: baseFreq,
      type: 'sine',
      volume: binauralConfig.carrier.volume || -20,
    })
      .connect(this.leftPanner)
      .connect(this.masterGain!)

    // Right ear oscillator (slightly different frequency for binaural effect)
    this.rightPanner = new Tone.Panner(1) // Full right
    this.rightOscillator = new Tone.Oscillator({
      frequency: baseFreq + beatFreq, // Creates beat frequency
      type: 'sine',
      volume: binauralConfig.carrier.volume || -20,
    })
      .connect(this.rightPanner)
      .connect(this.masterGain!)
  }

  private setupPadSynth(): void {
    this.padSynth = new Tone.PolySynth(Tone.Synth, {
      oscillator: { type: 'sine' },
      envelope: {
        attack: 2,
        decay: 1,
        sustain: 0.8,
        release: 4,
      },
      volume: -15,
    }).connect(this.reverb!)
  }

  private setupNoise(): void {
    this.noiseFilter = new Tone.Filter({
      type: 'lowpass',
      frequency: 1000,
      Q: 1,
    }).connect(this.masterGain!)

    this.noiseSynth = new Tone.Noise({
      type: 'pink',
      volume: -30,
    }).connect(this.noiseFilter)
  }

  async start(): Promise<void> {
    if (!this.isInitialized || this.isPlaying) return

    // Start all sound sources
    if (this.leftOscillator) this.leftOscillator.start()
    if (this.rightOscillator) this.rightOscillator.start()
    if (this.noiseSynth) this.noiseSynth.start()

    // Play ambient pad chord
    if (this.padSynth) {
      // Ambient chord
      const chord = ['C3', 'E3', 'G3', 'B3']
      this.padSynth.triggerAttack(chord)
    }

    // Fade in master volume
    if (this.masterGain) {
      this.masterGain.gain.rampTo(0.8, this.fadeInTime)
    }

    this.isPlaying = true
  }

  async stop(): Promise<void> {
    if (!this.isPlaying) return

    // Fade out
    if (this.masterGain) {
      await this.masterGain.gain.rampTo(0, this.fadeOutTime)
    }

    // Stop all sources
    if (this.leftOscillator) this.leftOscillator.stop()
    if (this.rightOscillator) this.rightOscillator.stop()
    if (this.noiseSynth) this.noiseSynth.stop()
    if (this.padSynth) this.padSynth.releaseAll()

    this.isPlaying = false
  }

  setPhase(phase: string): void {
    if (!this.isInitialized) return
    this.currentPhase = phase

    // Adjust audio based on phase
    switch (phase) {
      case 'decompression':
        // Alpha frequencies (10-12 Hz)
        this.setBinauralFrequency(11)
        if (this.noiseFilter) this.noiseFilter.frequency.rampTo(800, 2)
        break

      case 'immersion':
        // Transitioning to Theta (8-10 Hz)
        this.setBinauralFrequency(9)
        if (this.noiseFilter) this.noiseFilter.frequency.rampTo(1200, 3)
        break

      case 'amplification':
        // Deep Theta (4-6 Hz)
        this.setBinauralFrequency(5.5)
        if (this.noiseFilter) this.noiseFilter.frequency.rampTo(600, 3)
        if (this.padSynth) this.padSynth.volume.rampTo(-10, 2)
        break

      case 'dissolution':
        // Fade out, very low theta
        this.setBinauralFrequency(4)
        if (this.noiseFilter) this.noiseFilter.frequency.rampTo(400, 4)
        if (this.padSynth) this.padSynth.volume.rampTo(-20, 3)
        break
    }
  }

  private setBinauralFrequency(beatFreq: number): void {
    if (!this.leftOscillator || !this.rightOscillator) return

    const baseFreq = this.leftOscillator.frequency.value as number

    // Smoothly transition right oscillator to create new beat frequency
    this.rightOscillator.frequency.rampTo(baseFreq + beatFreq, 5)
  }

  setMasterVolume(volume: number): void {
    if (this.masterGain) {
      this.masterGain.gain.rampTo(volume, 0.5)
    }
  }

  dispose(): void {
    if (this.leftOscillator) this.leftOscillator.dispose()
    if (this.rightOscillator) this.rightOscillator.dispose()
    if (this.leftPanner) this.leftPanner.dispose()
    if (this.rightPanner) this.rightPanner.dispose()
    if (this.padSynth) this.padSynth.dispose()
    if (this.noiseSynth) this.noiseSynth.dispose()
    if (this.noiseFilter) this.noiseFilter.dispose()
    if (this.reverb) this.reverb.dispose()
    if (this.masterGain) this.masterGain.dispose()

    this.isInitialized = false
    this.isPlaying = false
  }
}
