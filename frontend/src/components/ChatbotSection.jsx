import { useState } from 'react';
import { Button } from './ui/Button';
import ScrollReveal from './ScrollReveal';
import { MessageCircle } from 'lucide-react';
import { API_BASE } from '../config';

export default function ChatbotSection() {
  const [query, setQuery] = useState('');
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);

  const ask = async (e) => {
    e.preventDefault();
    if (!query.trim()) return;
    setLoading(true);
    try {
      const res = await fetch(`${API_BASE}/chatbot/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query: query.trim() }),
      });
      const data = await res.json();
      if (res.ok) {
        setHistory((h) => [...h, { q: query.trim(), a: data.response }]);
        setQuery('');
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <section id="chatbot" className="py-24 bg-background border-t border-border/50">
      <div className="container mx-auto px-6 max-w-3xl">
        <ScrollReveal>
          <div className="text-center mb-10">
            <span className="text-primary text-sm font-semibold tracking-wider uppercase">Help</span>
            <h2 className="font-heading text-3xl md:text-4xl font-bold mt-2 flex items-center justify-center gap-2">
              <MessageCircle className="w-8 h-8 text-primary" />
              Assistant
            </h2>
            <p className="text-muted-foreground mt-2 text-sm">
              Rule-based answers for filing complaints and tracking status.
            </p>
          </div>
        </ScrollReveal>

        <form onSubmit={ask} className="flex flex-col sm:flex-row gap-3 mb-6">
          <input
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="e.g. How do I file a complaint?"
            className="flex-1 rounded-xl border border-border bg-card px-4 py-3 text-sm focus:ring-2 focus:ring-primary outline-none"
          />
          <Button type="submit" variant="hero" disabled={loading || !query.trim()} className="sm:w-32">
            {loading ? '…' : 'Ask'}
          </Button>
        </form>

        <div className="space-y-3">
          {history.map((item, i) => (
            <div key={i} className="glass-card rounded-xl p-4 text-sm">
              <p className="text-muted-foreground mb-1">You</p>
              <p className="text-foreground mb-3">{item.q}</p>
              <p className="text-muted-foreground mb-1">Assistant</p>
              <p className="text-foreground">{item.a}</p>
            </div>
          ))}
          {history.length === 0 && (
            <p className="text-center text-muted-foreground text-sm">Ask a question to get started.</p>
          )}
        </div>
      </div>
    </section>
  );
}
