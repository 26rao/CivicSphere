import { Shield } from 'lucide-react';

export default function Footer() {
  return (
    <footer className="py-12 border-t border-border bg-background">
      <div className="container mx-auto px-6">
        <div className="flex flex-col md:flex-row justify-between items-center gap-6">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-lg bg-primary flex items-center justify-center">
              <Shield className="w-4 h-4 text-primary-foreground" />
            </div>
            <span className="font-heading font-bold text-foreground">CivicSphere</span>
          </div>
          <p className="text-sm text-muted-foreground text-center">
            Manipal Institute of Technology · CSE 3243 Web Programming Lab · 2025-26
          </p>
          <div className="flex gap-6">
            <a href="#dashboard" className="text-sm text-muted-foreground hover:text-foreground transition-colors">
              Dashboard
            </a>
            <a href="#complaint" className="text-sm text-muted-foreground hover:text-foreground transition-colors">
              Complaints
            </a>
            <a href="#features" className="text-sm text-muted-foreground hover:text-foreground transition-colors">
              Features
            </a>
          </div>
        </div>
      </div>
    </footer>
  );
}
