import { ArrowRight, Sparkles, Bot, Eye } from 'lucide-react';

export default function HeroSection() {
  return (
    <section
      className="relative min-h-screen flex items-center overflow-hidden"
      style={{ background: 'var(--gradient-hero)' }}
    >
      <div className="absolute inset-0 overflow-hidden">
        <div className="absolute top-20 left-10 w-72 h-72 rounded-full bg-primary/10 blur-[100px] animate-float" />
        <div className="absolute bottom-20 right-10 w-96 h-96 rounded-full bg-accent/10 blur-[120px] animate-float-delayed" />
        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[600px] rounded-full bg-secondary/5 blur-[150px]" />
        <div
          className="absolute inset-0 opacity-[0.03]"
          style={{
            backgroundImage:
              'linear-gradient(hsl(0 0% 100%) 1px, transparent 1px), linear-gradient(90deg, hsl(0 0% 100%) 1px, transparent 1px)',
            backgroundSize: '60px 60px',
          }}
        />
      </div>

      <div className="container mx-auto px-6 relative z-10 pt-24">
        <div className="max-w-4xl mx-auto text-center">
          <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full border border-primary/30 bg-primary/10 mb-8 animate-slide-up">
            <Sparkles className="w-4 h-4 text-primary" />
            <span className="text-primary text-sm font-semibold">
              CivicSphere · AI-powered civic management
            </span>
          </div>

          <h1 className="font-heading text-5xl md:text-7xl font-bold leading-tight mb-6 text-slate-50 animate-slide-up-delayed">
            Smart complaints.{' '}
            <span className="gradient-text">Faster resolutions.</span>
          </h1>

          <p className="text-lg md:text-xl mb-10 max-w-2xl mx-auto text-slate-300 animate-slide-up-delayed-2 leading-relaxed">
            Integrated Civic &amp; Society Infrastructure Management — NLP classification,
            duplicate detection, computer vision, and live status tracking.
          </p>

          <div className="flex flex-col sm:flex-row gap-4 justify-center animate-slide-up-delayed-2">
            <a
              href="#complaint"
              className="inline-flex h-12 items-center justify-center gap-2 rounded-xl text-base px-8 font-medium bg-gradient-to-r from-primary to-accent text-primary-foreground shadow-md hover:opacity-95 w-full sm:w-auto"
            >
              File a Complaint <ArrowRight className="w-5 h-5" />
            </a>
            <a
              href="#dashboard"
              className="inline-flex h-12 items-center justify-center rounded-xl text-base px-8 font-medium border border-white/25 bg-white/10 text-white hover:bg-white/15 w-full sm:w-auto"
            >
              View Dashboard
            </a>
          </div>

          <div className="mt-16 flex flex-wrap justify-center gap-4">
            {[
              { icon: Bot, label: 'NLP Classification', value: '92% Accuracy' },
              { icon: Sparkles, label: 'Duplicate Detection', value: '88% Precision' },
              { icon: Eye, label: 'Image Validation', value: '86% Accuracy' },
            ].map((item) => (
              <div
                key={item.label}
                className="glass-dark rounded-2xl px-5 py-3 flex items-center gap-3 hover-lift cursor-default"
              >
                <div className="w-10 h-10 rounded-xl bg-primary/20 flex items-center justify-center">
                  <item.icon className="w-5 h-5 text-primary" />
                </div>
                <div className="text-left">
                  <p className="text-xs text-slate-400">{item.label}</p>
                  <p className="text-sm font-semibold text-slate-100">{item.value}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="absolute bottom-0 left-0 right-0 h-32 bg-gradient-to-t from-background to-transparent" />
    </section>
  );
}
