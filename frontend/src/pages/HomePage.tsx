/**
 * Homepage - Landing page atmosferica e misteriosa.
 */

import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import { Sparkles, Moon, Brain } from 'lucide-react'

export default function HomePage() {
  return (
    <div className="min-h-screen flex flex-col">
      {/* Hero Section */}
      <section className="relative flex-1 flex items-center justify-center overflow-hidden">
        {/* Background gradient animato */}
        <div className="absolute inset-0 bg-gradient-to-br from-dream-darker via-dream-dark to-dream-darker">
          <div className="absolute inset-0 opacity-30">
            <div className="absolute top-1/4 left-1/4 w-96 h-96 bg-dream-primary/20 rounded-full blur-3xl animate-pulse-slow" />
            <div className="absolute bottom-1/4 right-1/4 w-96 h-96 bg-dream-secondary/20 rounded-full blur-3xl animate-pulse-slow delay-1000" />
            <div className="absolute top-1/2 left-1/2 w-64 h-64 bg-dream-accent/10 rounded-full blur-3xl animate-float" />
          </div>
        </div>

        {/* Content */}
        <div className="relative z-10 text-center px-6 max-w-4xl mx-auto">
          <motion.div
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.8, ease: 'easeOut' }}
          >
            <Moon className="w-16 h-16 text-dream-primary mx-auto mb-8 animate-float" />

            <h1 className="text-5xl md:text-7xl font-bold mb-6">
              <span className="text-gradient">Sogna</span>
              <br />
              <span className="text-white/90">ciò che desideri</span>
            </h1>

            <p className="text-xl text-white/60 mb-12 max-w-2xl mx-auto leading-relaxed">
              Esperienze audio-visive immersive basate su neuroscienze del sonno.
              Prepara la tua mente per sogni straordinari.
            </p>

            <div className="flex flex-col sm:flex-row items-center justify-center gap-4">
              <Link to="/register" className="btn-primary text-lg px-8 py-4">
                Inizia il viaggio
              </Link>
              <Link to="/login" className="btn-secondary text-lg px-8 py-4">
                Ho già un account
              </Link>
            </div>
          </motion.div>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-24 px-6 bg-dream-dark/50">
        <div className="max-w-6xl mx-auto">
          <motion.div
            initial={{ opacity: 0 }}
            whileInView={{ opacity: 1 }}
            transition={{ duration: 0.8 }}
            className="grid md:grid-cols-3 gap-12"
          >
            {/* Feature 1 */}
            <div className="text-center">
              <div className="w-16 h-16 mx-auto mb-6 rounded-full bg-dream-primary/20 flex items-center justify-center">
                <Brain className="w-8 h-8 text-dream-primary" />
              </div>
              <h3 className="text-xl font-semibold mb-3">Basato su scienza</h3>
              <p className="text-white/60">
                Frequenze binaurali e tecniche di incubazione onirica validate
                dalla neuroscienza.
              </p>
            </div>

            {/* Feature 2 */}
            <div className="text-center">
              <div className="w-16 h-16 mx-auto mb-6 rounded-full bg-dream-secondary/20 flex items-center justify-center">
                <Sparkles className="w-8 h-8 text-dream-secondary" />
              </div>
              <h3 className="text-xl font-semibold mb-3">Personalizzato</h3>
              <p className="text-white/60">
                IA analizza il tuo desiderio onirico e genera esperienze
                audio-visive su misura.
              </p>
            </div>

            {/* Feature 3 */}
            <div className="text-center">
              <div className="w-16 h-16 mx-auto mb-6 rounded-full bg-dream-accent/20 flex items-center justify-center">
                <Moon className="w-8 h-8 text-dream-accent" />
              </div>
              <h3 className="text-xl font-semibold mb-3">4 Fasi scientifiche</h3>
              <p className="text-white/60">
                Decompressione, immersione, amplificazione e dissoluzione per
                massimizzare l'effetto.
              </p>
            </div>
          </motion.div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-24 px-6">
        <div className="max-w-3xl mx-auto text-center">
          <motion.div
            initial={{ opacity: 0, scale: 0.95 }}
            whileInView={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.6 }}
          >
            <h2 className="text-3xl md:text-4xl font-bold mb-6">
              Pronto a esplorare i tuoi sogni?
            </h2>
            <p className="text-white/60 mb-8">
              Pochi minuti prima di dormire. Una nuova dimensione onirica.
            </p>
            <Link to="/register" className="btn-primary text-lg px-10 py-4">
              Crea il tuo account
            </Link>
          </motion.div>
        </div>
      </section>

      {/* Footer minimal */}
      <footer className="py-8 px-6 border-t border-white/5">
        <div className="max-w-6xl mx-auto text-center text-white/40 text-sm">
          <p>
            DreamSeed non è un dispositivo medico.
            Le esperienze sono strumenti creativi e di benessere.
          </p>
        </div>
      </footer>
    </div>
  )
}
