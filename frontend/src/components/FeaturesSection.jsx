import ScrollReveal from './ScrollReveal';
import { Brain, Copy, ImageIcon, ClipboardList } from 'lucide-react';

const features = [
  {
    icon: Brain,
    title: 'NLP classification',
    body: 'TF-IDF + Logistic Regression routes complaints to Water, Garbage, Electricity, and more.',
  },
  {
    icon: Copy,
    title: 'Duplicate detection',
    body: 'SBERT embeddings with cosine similarity to flag similar open issues before they clutter the queue.',
  },
  {
    icon: ImageIcon,
    title: 'Image validation',
    body: 'MobileNet-based checks help ensure uploads are relevant civic evidence.',
  },
  {
    icon: ClipboardList,
    title: 'Work orders',
    body: 'Structured instructions and technician assignment for faster field response.',
  },
];

export default function FeaturesSection() {
  return (
    <section id="features" className="py-24 bg-background">
      <div className="container mx-auto px-6">
        <ScrollReveal>
          <div className="text-center mb-16">
            <span className="text-primary text-sm font-semibold tracking-wider uppercase">
              Platform
            </span>
            <h2 className="font-heading text-4xl md:text-5xl font-bold mt-3">
              Core <span className="gradient-text">Features</span>
            </h2>
            <p className="text-muted-foreground mt-4 max-w-xl mx-auto">
              Everything in one pipeline: validate input, classify, dedupe, and dispatch work orders.
            </p>
          </div>
        </ScrollReveal>

        <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
          {features.map((f, i) => (
            <ScrollReveal key={f.title} delay={i * 80}>
              <div className="glass-card rounded-2xl p-6 h-full hover-lift">
                <div className="w-12 h-12 rounded-xl bg-primary/10 text-primary flex items-center justify-center mb-4">
                  <f.icon className="w-6 h-6" />
                </div>
                <h3 className="font-heading text-lg font-semibold mb-2">{f.title}</h3>
                <p className="text-sm text-muted-foreground leading-relaxed">{f.body}</p>
              </div>
            </ScrollReveal>
          ))}
        </div>
      </div>
    </section>
  );
}
