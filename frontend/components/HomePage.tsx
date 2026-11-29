'use client';

import { useAuth } from '../lib/AuthContext';
import LandingPage from './LandingPage';
import Dashboard from './Dashboard';

export default function HomePage() {
  const { user, loading } = useAuth();

  // Show nothing while checking auth status to avoid flashes
  if (loading) {
    return null;
  }

  if (!user) {
    return <LandingPage />;
  }

  return <Dashboard />;
}
