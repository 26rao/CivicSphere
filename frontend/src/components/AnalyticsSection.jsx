import ScrollReveal from './ScrollReveal';

const metrics = [
  { label: 'Classification Accuracy', value: 92, color: 'bg-primary' },
  { label: 'Duplicate Detection', value: 88, color: 'bg-secondary' },
  { label: 'Image Validation', value: 86, color: 'bg-accent' },
  { label: 'User Satisfaction', value: 95, color: 'bg-success' },
];

const techStack = [
  { name: 'Django', role: 'Backend Framework' },
  { name: 'React', role: 'Frontend UI' },
  { name: 'Scikit-learn', role: 'ML Classification' },
  { name: 'SBERT', role: 'Semantic Similarity' },
  { name: 'MobileNet', role: 'Image CNN' },
  { name: 'PostgreSQL', role: 'Database (scale)' },
];

export default function AnalyticsSection() {
  return (
    <section id="analytics" className="py-24 bg-muted/30">
      <div className="container mx-auto px-6">
        <ScrollReveal>
          <div className="text-center mb-16">
            <span className="text-primary text-sm font-semibold tracking-wider uppercase">
              Performance
            </span>
            <h2 className="font-heading text-4xl md:text-5xl font-bold mt-3">
              System <span className="gradient-text">Analytics</span>
            </h2>
          </div>
        </ScrollReveal>

        <div className="grid lg:grid-cols-2 gap-8">
          <ScrollReveal>
            <div className="glass-card rounded-2xl p-8">
              <h3 className="font-heading text-xl font-semibold mb-6">AI Model Performance</h3>
              <div className="space-y-6">
                {metrics.map((m) => (
                  <div key={m.label}>
                    <div className="flex justify-between text-sm mb-2">
                      <span className="text-foreground font-medium">{m.label}</span>
                      <span className="text-muted-foreground">{m.value}%</span>
                    </div>
                    <div
                      className="w-full h-3 rounded-full bg-muted overflow-hidden"
                      style={{ '--progress-width': `${m.value}%` }}
                    >
                      <div
                        className={`h-full rounded-full ${m.color} transition-all duration-[2s] ease-out`}
                        style={{
                          width: `${m.value}%`,
                          animation: 'progressFill 2s ease-out forwards',
                        }}
                      />
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </ScrollReveal>

          <ScrollReveal delay={200}>
            <div className="glass-card rounded-2xl p-8">
              <h3 className="font-heading text-xl font-semibold mb-6">Technology Stack</h3>
              <div className="grid grid-cols-2 gap-4">
                {techStack.map((tech) => (
                  <div
                    key={tech.name}
                    className="p-4 rounded-xl bg-muted/50 hover:bg-primary/5 hover:border-primary/20 border border-transparent transition-all duration-300 cursor-default group"
                  >
                    <p className="font-heading font-semibold text-foreground group-hover:text-primary transition-colors">
                      {tech.name}
                    </p>
                    <p className="text-xs text-muted-foreground mt-1">{tech.role}</p>
                  </div>
                ))}
              </div>
            </div>
          </ScrollReveal>
        </div>
      </div>
    </section>
  );
}
