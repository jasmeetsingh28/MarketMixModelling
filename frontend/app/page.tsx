import { redirect } from 'next/navigation';
import LoginForm from '@/components/auth/login-form';

export default function Home() {
  // In a real app, we would check for an actual session
  // For this demo, we'll just redirect to dashboard if there's a simulated session
  const isAuthenticated = false;

  if (isAuthenticated) {
    redirect('/dashboard');
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-background to-secondary/20">
      <LoginForm />
    </div>
  );
}