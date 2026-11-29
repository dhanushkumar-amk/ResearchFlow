import type { Metadata } from 'next';
import HomePage from '../components/HomePage';

export const metadata: Metadata = {
  title: 'VeriRAG — Document Q&A with citations',
  description: 'Search your documents, ask questions, and inspect the passages behind each answer.',
};

export default function Home() {
  return <HomePage />;
}
