'use client';

import Image from 'next/image';
import Link from 'next/link';
import { useState, type ReactNode } from 'react';
import { motion, useReducedMotion } from 'framer-motion';
import { ArrowDown, ArrowRight, ArrowUpRight, BookOpen, Check, FileText, Layers3, Search, Terminal } from 'lucide-react';
import styles from './LandingPage.module.css';

const project = 'https://github.com/dhanushkumar-amk/ResearchFlow';
const documentation = `${project}/tree/main/verirag`;
const workspace = process.env.NEXT_PUBLIC_VERIRAG_URL?.trim();
const action = workspace ? 'Open VeriRAG' : 'Run VeriRAG locally';

const examples = [
  { label: 'Canopy survey', question: 'What was the average urban canopy coverage?', quote: 'Urban canopy coverage averaged 28 percent across central streets.' },
  { label: 'Field protocol', question: 'At what height should researchers measure air temperature?', quote: 'Researchers should measure air temperature 1.5 meters above the pavement.' },
  { label: 'Equipment guide', question: 'What air-temperature sensor model is listed?', quote: 'The air-temperature sensor model is T-408.' },
];

const features = [
  { title: 'Index your documents', icon: BookOpen, text: 'Upload PDF, DOCX, TXT, or Markdown. VeriRAG splits the text into searchable passages and keeps PDF page numbers where available.' },
  { title: 'Combine two kinds of search', icon: Search, text: 'Fuse dense Qdrant results with BM25 keyword matches. Enable Gemini embeddings or add an optional cross-encoder to rerank candidates.' },
  { title: 'Verify each quotation', icon: Check, text: 'LangGraph checks quotes against the cited passages. If none pass, it retries retrieval once, then reports insufficient evidence.' },
];

const questions = [
  { title: 'Do I need API keys?', text: 'You can run VeriRAG locally without keys using hashed-token vectors and extractive selection. Gemini enables semantic embeddings. Groq enables model-based evidence selection.' },
  { title: 'What does a citation verify?', text: 'It shows that the quotation appears in the cited passage. Review the original material to decide whether it answers your question and provides enough context.' },
  { title: 'Where are my documents stored?', text: 'The local workspace stores document text and vectors in SQLite. If you enable a model provider, requests may include document chunks or excerpts.' },
];

const commands = `cd verirag
python -m venv .venv
source .venv/bin/activate
pip install -e .
uvicorn verirag.main:create_app --factory`;

function Brand() {
  return (
    <Link href="/" className={styles.brand}>
      <span><Layers3 size={18} aria-hidden="true" /></span> VeriRAG
    </Link>
  );
}

function Reveal({ children, className }: { children: ReactNode; className?: string }) {
  const reduced = useReducedMotion();
  return (
    <motion.div
      className={className}
      initial={reduced ? false : { opacity: 0, y: 16 }}
      whileInView={{ opacity: 1, y: 0 }}
      viewport={{ once: true, amount: .12 }}
      transition={{ duration: reduced ? 0 : .45 }}
    >
      {children}
    </motion.div>
  );
}

export default function LandingPage() {
  const [selected, setSelected] = useState(0);
  const reduced = useReducedMotion();
  const example = examples[selected];
  const destination = workspace || '#setup';

  return (
    <div className={styles.page}>
      <header className={styles.header}>
        <div className={`${styles.shell} ${styles.nav}`}>
          <Brand />
          <nav aria-label="Main navigation">
            <a className={styles.navText} href="#demo">Demo</a>
            <a className={styles.navText} href="#evaluation">Evaluation</a>
            <a className={styles.primary} href={destination}>{action}<ArrowRight size={16} aria-hidden="true" /></a>
          </nav>
        </div>
      </header>

      <main>
        <section className={`${styles.shell} ${styles.hero}`} aria-labelledby="hero-title">
          <motion.div initial={reduced ? false : { opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: reduced ? 0 : .52 }}>
            <h1 id="hero-title">Ask your documents.<br /><em>See the evidence.</em></h1>
            <p>Find answers in the material you already have. VeriRAG returns exact excerpts, so you can see where each answer came from.</p>
            <div className={styles.actions}>
              <a href="#demo" className={styles.primary}>Try the demo <ArrowDown size={16} aria-hidden="true" /></a>
              <a href={destination} className={styles.secondary}>{action}<ArrowRight size={16} aria-hidden="true" /></a>
            </div>
          </motion.div>
          <motion.div className={styles.heroArt} initial={reduced ? false : { opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: reduced ? 0 : .6, delay: reduced ? 0 : .1 }}>
            <Image src="/landing/verirag-evidence.webp" alt="" fill sizes="(max-width: 800px) 100vw, 620px" preload />
          </motion.div>
        </section>

        <section id="demo" className={styles.demo} aria-labelledby="demo-title">
          <Reveal className={`${styles.shell} ${styles.demoGrid}`}>
            <div>
              <h2 id="demo-title">Follow an answer to its source.</h2>
              <p>Choose a document from the sample dataset to see its question, excerpt, and citation.</p>
              <div className={styles.choices} role="group" aria-label="Example sources">
                {examples.map((item, index) => (
                  <button key={item.label} type="button" aria-pressed={selected === index} onClick={() => setSelected(index)}>
                    <FileText size={17} aria-hidden="true" /> {item.label} <ArrowRight size={16} aria-hidden="true" />
                  </button>
                ))}
              </div>
            </div>
            <div className={styles.exhibit} aria-live="polite">
              <motion.div key={example.label} initial={reduced ? false : { opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: reduced ? 0 : .22 }}>
                <h3>{example.question}</h3>
                <blockquote>“{example.quote}”</blockquote>
                <p><FileText size={15} aria-hidden="true" /> {example.label} · passage 1</p>
              </motion.div>
            </div>
          </Reveal>
        </section>

        <section className={`${styles.shell} ${styles.section}`} aria-labelledby="workflow-title">
          <Reveal>
            <h2 id="workflow-title">From upload to cited answer</h2>
            <div className={styles.featureGrid}>
              {features.map(({ title, icon: Icon, text }) => (
                <article key={title}>
                  <span className={styles.tile}><Icon size={21} aria-hidden="true" /></span>
                  <h3>{title}</h3>
                  <p>{text}</p>
                </article>
              ))}
            </div>
          </Reveal>
        </section>

        <section id="evaluation" className={styles.evaluation} aria-labelledby="eval-title">
          <Reveal className={`${styles.shell} ${styles.evalGrid}`}>
            <div className={styles.detailArt}><Image src="/landing/verirag-retrieval.webp" alt="" fill sizes="(max-width: 800px) 100vw, 520px" /></div>
            <div>
              <h2 id="eval-title">Test how well retrieval works.</h2>
              <p>Compare dense, hybrid, and optional reranked retrieval on the same labeled questions.</p>
              <dl>
                <div><dt>Document Recall@5</dt><dd>Did the expected source make the first five results?</dd></div>
                <div><dt>Citation coverage</dt><dd>Did an excerpt cite a reference source?</dd></div>
                <div><dt>p95 answer latency</dt><dd>How long did the slower requests take?</dd></div>
              </dl>
              <a href={`${documentation}#benchmark-and-tests`}>View benchmark instructions <ArrowUpRight size={15} aria-hidden="true" /></a>
            </div>
          </Reveal>
        </section>

        <section id="setup" className={`${styles.shell} ${styles.section}`} aria-labelledby="setup-title">
          <Reveal className={styles.setup}>
            <div>
              <h2 id="setup-title">Run it with your own documents.</h2>
              <p>Clone the repository, then start the FastAPI workspace with Python 3.11 or later.</p>
              <a href={`${documentation}#run-locally`} className={styles.primary}>Read the setup guide <ArrowUpRight size={16} aria-hidden="true" /></a>
            </div>
            <div className={styles.terminal}>
              <div><Terminal size={17} aria-hidden="true" /> Local setup</div>
              <pre><code>{commands}</code></pre>
            </div>
          </Reveal>
        </section>

        <section className={`${styles.shell} ${styles.faq}`} aria-labelledby="faq-title">
          <Reveal>
            <h2 id="faq-title">Frequently asked questions</h2>
            {questions.map(({ title, text }) => <details key={title}><summary>{title}</summary><p>{text}</p></details>)}
          </Reveal>
        </section>
      </main>

      <footer className={`${styles.shell} ${styles.footer}`}>
        <Brand />
        <div><Link href="/login">ResearchFlow sign in</Link><a href={project}>GitHub <ArrowUpRight size={14} aria-hidden="true" /></a></div>
      </footer>
    </div>
  );
}
