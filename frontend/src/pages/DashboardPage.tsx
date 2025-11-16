/**
 * DashboardPage - Lista esperienze dell'utente.
 */

import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Play, Trash2, Moon, Plus, Loader2 } from 'lucide-react'
import { dreamsApi } from '../services/api'

interface Experience {
  id: number
  prompt: string
  category: string
  status: string
  duration_seconds: number
  play_count: number
  created_at: string
}

export default function DashboardPage() {
  const [experiences, setExperiences] = useState<Experience[]>([])
  const [loading, setLoading] = useState(true)
  const [deleting, setDeleting] = useState<number | null>(null)

  useEffect(() => {
    loadExperiences()
  }, [])

  const loadExperiences = async () => {
    try {
      const data = await dreamsApi.list()
      setExperiences(data.experiences)
    } catch (err) {
      console.error('Error loading experiences:', err)
    } finally {
      setLoading(false)
    }
  }

  const handleDelete = async (id: number) => {
    if (!confirm('Eliminare questa esperienza?')) return

    setDeleting(id)
    try {
      await dreamsApi.delete(id)
      setExperiences((prev) => prev.filter((exp) => exp.id !== id))
    } catch (err) {
      console.error('Error deleting:', err)
    } finally {
      setDeleting(null)
    }
  }

  const getCategoryColor = (category: string) => {
    const colors: Record<string, string> = {
      volo: 'bg-blue-500/20 text-blue-300',
      amore: 'bg-pink-500/20 text-pink-300',
      avventura: 'bg-green-500/20 text-green-300',
      cosmico: 'bg-purple-500/20 text-purple-300',
      natura: 'bg-emerald-500/20 text-emerald-300',
      potere: 'bg-orange-500/20 text-orange-300',
      erotico: 'bg-red-500/20 text-red-300',
    }
    return colors[category] || 'bg-gray-500/20 text-gray-300'
  }

  if (loading) {
    return (
      <div className="min-h-screen pt-24 flex items-center justify-center">
        <Loader2 className="w-8 h-8 animate-spin text-dream-primary" />
      </div>
    )
  }

  return (
    <div className="min-h-screen pt-24 pb-12 px-6">
      <div className="max-w-6xl mx-auto">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="flex items-center justify-between mb-8"
        >
          <div>
            <h1 className="text-3xl font-bold mb-2">I miei sogni</h1>
            <p className="text-white/60">
              {experiences.length} esperienze generate
            </p>
          </div>
          <Link to="/generate" className="btn-primary flex items-center gap-2">
            <Plus className="w-5 h-5" />
            Nuovo sogno
          </Link>
        </motion.div>

        {experiences.length === 0 ? (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="card text-center py-16"
          >
            <Moon className="w-16 h-16 text-white/20 mx-auto mb-4" />
            <h3 className="text-xl font-medium mb-2">
              Nessuna esperienza ancora
            </h3>
            <p className="text-white/50 mb-6">
              Genera la tua prima esperienza onirica
            </p>
            <Link to="/generate" className="btn-primary inline-flex items-center gap-2">
              <Sparkles className="w-5 h-5" />
              Inizia ora
            </Link>
          </motion.div>
        ) : (
          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
            {experiences.map((exp, idx) => (
              <motion.div
                key={exp.id}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: idx * 0.1 }}
                className="card group hover:border-dream-primary/30 transition-colors"
              >
                <div className="flex items-start justify-between mb-4">
                  <span
                    className={`text-xs px-2 py-1 rounded-full ${getCategoryColor(
                      exp.category
                    )}`}
                  >
                    {exp.category}
                  </span>
                  <button
                    onClick={() => handleDelete(exp.id)}
                    disabled={deleting === exp.id}
                    className="text-white/30 hover:text-red-400 transition-colors"
                  >
                    {deleting === exp.id ? (
                      <Loader2 className="w-4 h-4 animate-spin" />
                    ) : (
                      <Trash2 className="w-4 h-4" />
                    )}
                  </button>
                </div>

                <p className="text-white/80 mb-4 line-clamp-3">{exp.prompt}</p>

                <div className="flex items-center justify-between text-sm text-white/50 mb-4">
                  <span>{Math.floor(exp.duration_seconds / 60)} min</span>
                  <span>{exp.play_count} riproduzioni</span>
                </div>

                <Link
                  to={`/experience/${exp.id}`}
                  className="btn-secondary w-full flex items-center justify-center gap-2"
                >
                  <Play className="w-4 h-4" />
                  Riproduci
                </Link>

                <div className="mt-3 text-xs text-white/30">
                  {new Date(exp.created_at).toLocaleDateString('it-IT')}
                </div>
              </motion.div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

// Add missing import
import { Sparkles } from 'lucide-react'
