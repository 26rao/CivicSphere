import { useState, useEffect } from 'react';
import { Menu, X, Shield } from 'lucide-react';

export default function Navbar() {
  const [scrolled, setScrolled] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);

  useEffect(() => {
    const handleScroll = () => setScrolled(window.scrollY > 20);
    window.addEventListener('scroll', handleScroll);
    return () => window.removeEventListener('scroll', handleScroll);
  }, []);

  const links = [
    { label: 'Dashboard', href: '#dashboard' },
    { label: 'File Complaint', href: '#complaint' },
    { label: 'Features', href: '#features' },
    { label: 'Analytics', href: '#analytics' },
    { label: 'Assistant', href: '#chatbot' },
  ];

  return (
    <nav
      className={`fixed top-0 left-0 right-0 z-50 transition-all duration-500 border-b border-border/40 bg-background/90 backdrop-blur-lg ${
        scrolled ? 'shadow-md py-3' : 'py-4 shadow-sm'
      }`}
    >
      <div className="container mx-auto flex items-center justify-between px-6">
        <a href="/" className="flex items-center gap-2 group">
          <div className="w-9 h-9 rounded-lg bg-primary flex items-center justify-center group-hover:scale-110 transition-transform duration-300">
            <Shield className="w-5 h-5 text-primary-foreground" />
          </div>
          <span data-testid="brand" className="font-heading text-xl font-bold text-foreground">
            Civic<span className="gradient-text">Sphere</span>
          </span>
        </a>

        <div className="hidden md:flex items-center gap-8">
          {links.map((l) => (
            <a
              key={l.label}
              href={l.href}
              className="text-muted-foreground hover:text-foreground transition-colors duration-300 text-sm font-medium relative after:content-[''] after:absolute after:bottom-[-4px] after:left-0 after:w-0 after:h-[2px] after:bg-primary after:transition-all after:duration-300 hover:after:w-full"
            >
              {l.label}
            </a>
          ))}
          <a
            href="#complaint"
            className="inline-flex h-9 items-center justify-center rounded-lg px-4 text-sm font-medium bg-gradient-to-r from-primary to-accent text-primary-foreground shadow-md hover:opacity-95 transition-opacity"
          >
            Get Started
          </a>
        </div>

        <button
          type="button"
          className="md:hidden text-foreground"
          onClick={() => setMobileOpen(!mobileOpen)}
          aria-label="Toggle menu"
        >
          {mobileOpen ? <X /> : <Menu />}
        </button>
      </div>

      {mobileOpen && (
        <div className="md:hidden glass-card mt-2 mx-4 rounded-xl p-4 animate-slide-up">
          {links.map((l) => (
            <a
              key={l.label}
              href={l.href}
              className="block py-3 px-4 text-muted-foreground hover:text-foreground hover:bg-muted rounded-lg transition-all"
              onClick={() => setMobileOpen(false)}
            >
              {l.label}
            </a>
          ))}
          <a
            href="#complaint"
            onClick={() => setMobileOpen(false)}
            className="mt-3 inline-flex w-full h-10 items-center justify-center rounded-lg font-medium bg-gradient-to-r from-primary to-accent text-primary-foreground shadow-md"
          >
            Get Started
          </a>
        </div>
      )}
    </nav>
  );
}
