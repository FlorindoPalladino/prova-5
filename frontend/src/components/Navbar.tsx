/**
 * Navbar component - minimal e atmosferica.
 */

import { Link } from 'react-router-dom'
import { Moon, User, LogOut } from 'lucide-react'
import { useAuthStore } from '../utils/store'
import { motion } from 'framer-motion'

export default function Navbar() {
  const { isAuthenticated, user, logout } = useAuthStore()

  return (
    <motion.nav
      initial={{ opacity: 0, y: -20 }}
      animate={{ opacity: 1, y: 0 }}
      className="fixed top-0 left-0 right-0 z-50 glass"
    >
      <div className="max-w-7xl mx-auto px-6 py-4">
        <div className="flex items-center justify-between">
          {/* Logo */}
          <Link
            to="/"
            className="flex items-center space-x-2 group"
          >
            <Moon className="w-6 h-6 text-dream-primary group-hover:animate-pulse" />
            <span className="text-xl font-semibold text-gradient">
              DreamSeed
            </span>
          </Link>

          {/* Navigation */}
          <div className="flex items-center space-x-6">
            {isAuthenticated ? (
              <>
                <Link
                  to="/generate"
                  className="text-white/70 hover:text-dream-primary transition-colors"
                >
                  Genera
                </Link>
                <Link
                  to="/dashboard"
                  className="text-white/70 hover:text-dream-primary transition-colors"
                >
                  I miei sogni
                </Link>

                <div className="flex items-center space-x-4 pl-4 border-l border-white/10">
                  <div className="text-sm">
                    <span className="text-white/50">Crediti:</span>{' '}
                    <span className="text-dream-secondary font-medium">
                      {user?.credits_remaining || 0}
                    </span>
                  </div>

                  <button
                    onClick={logout}
                    className="flex items-center space-x-1 text-white/50 hover:text-red-400 transition-colors"
                  >
                    <LogOut className="w-4 h-4" />
                    <span className="text-sm">Esci</span>
                  </button>
                </div>
              </>
            ) : (
              <>
                <Link
                  to="/login"
                  className="text-white/70 hover:text-white transition-colors"
                >
                  Accedi
                </Link>
                <Link to="/register" className="btn-primary text-sm">
                  Inizia ora
                </Link>
              </>
            )}
          </div>
        </div>
      </div>
    </motion.nav>
  )
}
