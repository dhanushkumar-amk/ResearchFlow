import Image from 'next/image';
import Link from 'next/link';
import { ArrowRight, ArrowUpRight, FileText, Layers3 } from 'lucide-react';
import ObservatoryArt from './ObservatoryArt';

const project = 'https://github.com/dhanushkumar-amk/ResearchFlow';
const quickstart = `${project}/tree/main/verirag#run-locally`;
const workspace = process.env.NEXT_PUBLIC_VERIRAG_URL?.trim();
const destination = workspace || quickstart;
const action = workspace ? 'Open VeriRAG' : 'Run VeriRAG locally';

const features = [
  {
    title: 'Build a source library',
    description: 'Upload PDF, DOCX, TXT, or Markdown. VeriRAG splits the text into searchable passages and preserves page numbers for PDFs.',
    image: '/landing/library.webp',
    tone: 'amber',
  },
  {
    title: 'Search by meaning and keywords',
    description: 'Combine Qdrant vector search with BM25. Enable Gemini embeddings for semantic search, or add a cross-encoder to rerank hybrid results.',
    image: '/landing/research.webp',
    tone: 'blue',
  },
  {
    title: 'Check the quoted evidence',
    description: 'Read the exact passages behind an answer. VeriRAG checks each quote against its cited source and retries once when no excerpt passes.',
    image: '/landing/reports.webp',
    tone: 'mint',
  },
];

const steps = [
  { title: 'Add your documents', description: 'Upload the material you want to search, from lecture notes to project documentation.' },
  { title: 'Ask a specific question', description: 'Choose a retrieval method and let the LangGraph workflow find candidate passages.' },
  { title: 'Read the answer and trace', description: 'Check the quoted excerpt, document name, page when available, and retrieval steps.' },
];

function VeriRagBrand() {
  return (
    <Link href="/" className="rf-brand">
      <span className="rf-brand-mark"><Layers3 size={19} aria-hidden="true" /></span>
      <span>VeriRAG</span>
    </Link>
  );
}

export default function LandingPage() {
  return (
    <div className="rf-public">
      <header className="rf-public-bar">
        <div className="rf-public-width rf-public-nav">
          <VeriRagBrand />
          <nav className="flex items-center gap-2 sm:gap-6" aria-label="Main navigation">
            <a href="#process" className="hidden text-sm font-medium sm:inline">How it works</a>
            <a href={destination} className="rf-public-action">{action} <ArrowRight size={15} aria-hidden="true" /></a>
          </nav>
        </div>
      </header>

      <main>
        <section className="rf-public-width rf-public-hero" aria-labelledby="public-title">
          <div className="rf-public-hero-copy">
            <h1 id="public-title">Ask your documents. See the evidence.</h1>
            <p>Search your source library, get answers built from exact excerpts, and see which document and passage each quote came from.</p>
            <div className="rf-public-hero-actions">
              <a href={destination} className="rf-public-action">{action} <ArrowRight size={17} aria-hidden="true" /></a>
              <a href="#process" className="rf-public-secondary">See how it works</a>
            </div>
          </div>

          <figure className="rf-hero-preview">
            <div className="rf-observatory rf-hero-preview-art" aria-hidden="true">
              <Image src="/landing/research-desk.webp" alt="" fill sizes="(max-width: 760px) 100vw, 600px" preload />
            </div>
            <figcaption className="rf-hero-preview-sheet">
              <span className="rf-hero-preview-label"><FileText size={16} aria-hidden="true" /> Example answer</span>
              <p className="rf-hero-preview-title">What was the average canopy coverage?</p>
              <blockquote className="my-3 border-l-2 border-brand pl-3 text-sm leading-relaxed">
                “Urban canopy coverage averaged 28 percent across central streets.”
              </blockquote>
              <p className="text-xs font-semibold text-brand">Canopy survey · passage 1</p>
            </figcaption>
          </figure>
        </section>

        <section id="workflow" className="rf-public-width rf-public-workflow" aria-labelledby="workflow-title">
          <h2 id="workflow-title">From documents to evidence</h2>
          <div className="rf-public-grid">
            {features.map(({ title, description, image, tone }) => (
              <article key={title} className="rf-public-feature" data-tone={tone}>
                <div className="rf-public-feature-art">
                  <Image src={image} alt="" fill sizes="(max-width: 760px) 100vw, (max-width: 1240px) 33vw, 390px" />
                </div>
                <h3>{title}</h3>
                <p>{description}</p>
              </article>
            ))}
          </div>
        </section>

        <section id="process" className="rf-public-process" aria-labelledby="process-title">
          <div className="rf-public-width rf-process-inner">
            <div>
              <h2 id="process-title">How it works</h2>
              <ol>
                {steps.map(({ title, description }) => (
                  <li key={title}>
                    <h3>{title}</h3>
                    <p>{description}</p>
                  </li>
                ))}
              </ol>
            </div>
            <figure className="rf-example">
              <figcaption><FileText size={17} aria-hidden="true" /> Retrieval benchmark</figcaption>
              <div className="rf-example-body">
                <p className="rf-example-title">Compare retrieval on the same questions.</p>
                <dl>
                  <div><dt>Compare</dt><dd>Dense, hybrid, and optional reranked retrieval.</dd></div>
                  <div><dt>Measure</dt><dd>Document Recall@5, expected-phrase hit rate, and p95 answer latency.</dd></div>
                </dl>
                <a className="mt-4 inline-block text-sm font-semibold text-brand hover:underline" href={`${project}/tree/main/verirag#benchmark-and-tests`}>View benchmark instructions</a>
              </div>
            </figure>
          </div>
        </section>

        <section className="rf-public-width rf-public-invitation" aria-labelledby="invitation-title">
          <ObservatoryArt className="rf-public-landscape" sizes="(max-width: 760px) 100vw, 450px" />
          <div>
            <h2 id="invitation-title">Start with one document.</h2>
            <p>Upload something you know well and ask a question you can check against the source.</p>
            <a href={destination} className="rf-public-action">{action} <ArrowRight size={16} aria-hidden="true" /></a>
          </div>
        </section>
      </main>

      <footer className="rf-public-width rf-public-footer">
        <VeriRagBrand />
        <div className="flex flex-wrap justify-end gap-x-5 gap-y-2">
          <Link href="/login" className="text-sm font-medium">ResearchFlow sign in</Link>
          <a href={project} className="inline-flex items-center gap-2 text-sm font-medium">View on GitHub <ArrowUpRight size={15} aria-hidden="true" /></a>
        </div>
      </footer>
    </div>
  );
}
