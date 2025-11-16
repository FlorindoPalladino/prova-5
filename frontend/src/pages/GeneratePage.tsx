/**
 * GeneratePage - Pagina per generare nuove esperienze oniriche.
 */

import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Sparkles, Loader2, Moon, Clock } from 'lucide-react'
import { dreamsApi } from '../services/api'

export default function GeneratePage() {
  const [prompt, setPrompt] = useState('')
  const [duration, setDuration] = useState(180)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const navigate = useNavigate()

  const examplePrompts = [
    'Voglio sognare di volare tra le nuvole',
    'Voglio sognare di esplorare una foresta incantata',
    'Voglio sognare di navigare nello spazio profondo',
    'Voglio sognare di nuotare in un mare calmo',
    'Voglio sognare di camminare in una città futuristica',
  ]

  const handleGenerate = async () => {
    if (!prompt.trim()) {
      setError('Inserisci il tuo desiderio onirico')
      return
    }

    setError('')
    setLoading(true)

    try {
      const experience = await dreamsApi.generate(prompt, duration)
      // Redirect all'esperienza generata
      navigate(`/experience/${experience.id}`)
    } catch (err: any) {
      if (err.response?.status === 402) {
        setError('Crediti insufficienti. Acquista crediti per continuare.')
      } else {
        setError(err.response?.data?.detail || 'Errore durante la generazione')
      }
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen pt-24 pb-12 px-6">
      <div className="max-w-3xl mx-auto">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="text-center mb-12"
        >
          <Moon className="w-12 h-12 text-dream-primary mx-auto mb-4" />
          <h1 className="text-3xl md:text-4xl font-bold mb-4">
            Cosa vuoi sognare?
          </h1>
          <p className="text-white/60">
            Descrivi il tuo desiderio onirico. L'IA analizzerà il tuo intento
            e genererà un'esperienza audio-visiva personalizzata.
          </p>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
          className="card"
        >
          {/* Prompt Input */}
          <div className="mb-6">
            <label className="block text-sm text-white/70 mb-3">
              Il tuo desiderio onirico
            </label>
            <textarea
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
              className="input-field min-h-[120px] resize-none"
              placeholder="Voglio sognare di..."
              maxLength={500}
            />
            <div className="text-right text-xs text-white/30 mt-1">
              {prompt.length}/500 caratteri
            </div>
          </div>

          {/* Example prompts */}
          <div className="mb-6">
            <label className="block text-sm text-white/50 mb-3">
              Esempi di ispirazione:
            </label>
            <div className="flex flex-wrap gap-2">
              {examplePrompts.map((example, idx) => (
                <button
                  key={idx}
                  onClick={() => setPrompt(example)}
                  className="text-xs px-3 py-1.5 rounded-full bg-white/5
                           hover:bg-dream-primary/20 text-white/60 hover:text-white
                           transition-colors border border-white/10"
                >
                  {example}
                </button>
              ))}
            </div>
          </div>

          {/* Duration */}
          <div className="mb-8">
            <label className="block text-sm text-white/70 mb-3">
              <Clock className="w-4 h-4 inline mr-2" />
              Durata esperienza: {Math.floor(duration / 60)}:
              {(duration % 60).toString().padStart(2, '0')}
            </label>
            <input
              type="range"
              min={120}
              max={300}
              step={30}
              value={duration}
              onChange={(e) => setDuration(Number(e.target.value))}
              className="w-full accent-dream-primary"
            />
            <div className="flex justify-between text-xs text-white/30 mt-1">
              <span>2 min</span>
              <span>3 min</span>
              <span>5 min</span>
            </div>
          </div>

          {/* Error */}
          {error && (
            <div className="text-red-400 text-sm bg-red-400/10 p-3 rounded-lg mb-4">
              {error}
            </div>
          )}

          {/* Generate Button */}
          <button
            onClick={handleGenerate}
            disabled={loading || !prompt.trim()}
            className="btn-primary w-full flex items-center justify-center gap-2 text-lg py-4"
          >
            {loading ? (
              <>
                <Loader2 className="w-5 h-5 animate-spin" />
                Generando esperienza...
              </>
            ) : (
              <>
                <Sparkles className="w-5 h-5" />
                Genera esperienza onirica
              </>
            )}
          </button>

          <p className="text-xs text-white/30 text-center mt-4">
            La generazione consumerà 1 credito dal tuo account.
          </p>
        </motion.div>
      </div>
    </div>
  )
}
