import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { Shield, Eye, EyeOff, Loader2 } from 'lucide-react'
import { useAuth } from '@/contexts/AuthContext'
import { useLanguage } from '@/contexts/LanguageContext'
import { Button } from '@/components/ui/Button'
import { Input } from '@/components/ui/Input'
import { Card, CardHeader, CardTitle, CardDescription, CardContent, CardFooter } from '@/components/ui/Card'
import { useToast } from '@/components/ui/Toaster'

const loginSchema = z.object({
  email: z.string().email('Invalid email address'),
  password: z.string().min(8, 'Password must be at least 8 characters'),
})

type LoginForm = z.infer<typeof loginSchema>

export function LoginPage() {
  const { login, isLoading: authLoading } = useAuth()
  const { t } = useLanguage()
  const toast = useToast()
  const [showPassword, setShowPassword] = useState(false)
  const [isLoading, setIsLoading] = useState(false)

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<LoginForm>({
    resolver: zodResolver(loginSchema),
    defaultValues: {
      email: 'admin@sylvie.local',
      password: 'changeme123',
    },
  })

  const onSubmit = async (data: LoginForm) => {
    setIsLoading(true)
    try {
      await login(data.email, data.password)
      toast.success(t('auth.login'), t('common.success'))
    } catch (error) {
      toast.error(t('auth.login'), error instanceof Error ? error.message : t('error.unknown'))
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-secops-dark px-4">
      <Card className="w-full max-w-md" variant="elevated">
        <CardHeader className="text-center">
          <div className="mx-auto mb-4 w-12 h-12 rounded-xl bg-primary-600 flex items-center justify-center">
            <Shield className="h-7 w-7 text-white" />
          </div>
          <CardTitle className="text-2xl">{t('auth.login')}</CardTitle>
          <CardDescription>Sign in to your Sylvie account</CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
            <Input
              label={t('auth.email')}
              type="email"
              placeholder="admin@sylvie.local"
              error={errors.email?.message}
              {...register('email')}
              autoComplete="email"
              disabled={isLoading || authLoading}
            />
            <div className="relative">
              <Input
                label={t('auth.password')}
                type={showPassword ? 'text' : 'password'}
                placeholder="••••••••"
                error={errors.password?.message}
                {...register('password')}
                autoComplete="current-password"
                disabled={isLoading || authLoading}
              />
              <button
                type="button"
                className="absolute inset-y-0 left-4 flex items-center text-secops-muted hover:text-secops-text"
                onClick={() => setShowPassword(!showPassword)}
                aria-label={showPassword ? 'Hide password' : 'Show password'}
              >
                {showPassword ? <EyeOff className="h-5 w-5" /> : <Eye className="h-5 w-5" />}
              </button>
            </div>
            
            <div className="flex items-center justify-between">
              <label className="flex items-center gap-2 text-sm text-secops-muted cursor-pointer">
                <input type="checkbox" className="rounded border-secops-border bg-secops-card text-primary-600 focus:ring-primary-500" />
                <span>{t('auth.remember')}</span>
              </label>
              <a href="#" className="text-sm text-primary-400 hover:text-primary-300">{t('auth.forgot')}</a>
            </div>

            <Button type="submit" className="w-full" loading={isLoading || authLoading}>
              {isLoading || authLoading ? (
                <>
                  <Loader2 className="h-4 w-4 animate-spin" />
                  {t('auth.loggingIn')}
                </>
              ) : (
                t('auth.login')
              )}
            </Button>
          </form>
        </CardContent>
        <CardFooter className="flex-col gap-4">
          <p className="text-sm text-secops-muted text-center">
            {t('auth.noAccount')} <a href="#" className="text-primary-400 hover:text-primary-300">{t('auth.signup')}</a>
          </p>
          <div className="text-xs text-secops-muted text-center font-mono bg-secops-dark px-3 py-2 rounded">
            Demo: admin@sylvie.local / changeme123
          </div>
        </CardFooter>
      </Card>
    </div>
  )
}