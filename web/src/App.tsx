import React, { Suspense } from 'react'
import { Routes, Route, Navigate } from 'react-router-dom'
import { useAuth } from './contexts/AuthContext'
import { ToasterProvider } from './components/ui/Toaster'
import { Layout } from './components/layout/Layout'
import { LoginPage } from './pages/LoginPage'

// Lazy load heavy pages
const DashboardPage = React.lazy(() => import('./pages/DashboardPage'))
const EngagementsPage = React.lazy(() => import('./pages/EngagementsPage'))
const LabsPage = React.lazy(() => import('./pages/LabsPage'))
const ReportsPage = React.lazy(() => import('./pages/ReportsPage'))
const SettingsPage = React.lazy(() => import('./pages/SettingsPage'))
const TerminalPage = React.lazy(() => import('./pages/TerminalPage'))

function LoadingFallback() {
  return (
    <div className="min-h-screen flex items-center justify-center bg-secops-dark">
      <div className="flex items-center justify-center gap-2 text-secops-muted">
        <svg className="animate-spin h-8 w-8 text-primary-500" viewBox="0 0 24 24">
          <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
          <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
        </svg>
        <span>Loading...</span>
      </div>
    </div>
  )
}

function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const { isAuthenticated, isLoading } = useAuth()
  
  if (isLoading) {
    return <LoadingFallback />
  }
  
  if (!isAuthenticated) {
    return <Navigate to="/login" replace />
  }
  
  return <>{children}</>
}

function PublicRoute({ children }: { children: React.ReactNode }) {
  const { isAuthenticated, isLoading } = useAuth()
  
  if (isLoading) {
    return <LoadingFallback />
  }
  
  if (isAuthenticated) {
    return <Navigate to="/" replace />
  }
  
  return <>{children}</>
}

export function App() {
  return (
    <ToasterProvider>
      <Routes>
        <Route path="/login" element={
          <PublicRoute>
            <LoginPage />
          </PublicRoute>
        } />
        <Route element={
          <ProtectedRoute>
            <Layout />
          </ProtectedRoute>
        }>
          <Route path="/" element={
            <Suspense fallback={<LoadingFallback />}>
              <DashboardPage />
            </Suspense>
          } />
          <Route path="/engagements" element={
            <Suspense fallback={<LoadingFallback />}>
              <EngagementsPage />
            </Suspense>
          } />
          <Route path="/engagements/:id" element={
            <Suspense fallback={<LoadingFallback />}>
              <EngagementsPage />
            </Suspense>
          } />
          <Route path="/labs" element={
            <Suspense fallback={<LoadingFallback />}>
              <LabsPage />
            </Suspense>
          } />
          <Route path="/reports" element={
            <Suspense fallback={<LoadingFallback />}>
              <ReportsPage />
            </Suspense>
          } />
          <Route path="/settings" element={
            <Suspense fallback={<LoadingFallback />}>
              <SettingsPage />
            </Suspense>
          } />
          <Route path="/terminal" element={
            <Suspense fallback={<LoadingFallback />}>
              <TerminalPage />
            </Suspense>
          } />
        </Route>
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </ToasterProvider>
  )
}

export default App