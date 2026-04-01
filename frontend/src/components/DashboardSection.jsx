import { useEffect, useState, useRef, useCallback } from 'react';
import ScrollReveal from './ScrollReveal';
import {
  AlertTriangle,
  CheckCircle,
  Clock,
  TrendingUp,
  Users,
  FileText,
  ImageIcon,
  Loader2,
} from 'lucide-react';
import { API_BASE } from '../config';

const EMPTY_STATS = {
  total: 0,
  resolved: 0,
  in_progress: 0,
  duplicates: 0,
  resolution_rate_percent: 0,
};

function CountUp({ end, duration = 2000, suffix = '' }) {
  const [count, setCount] = useState(0);
  const ref = useRef(null);
  const started = useRef(false);

  useEffect(() => {
    const safeEnd = Number.isFinite(end) ? Math.max(0, Math.floor(end)) : 0;
    const observer = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting && !started.current) {
          started.current = true;
          const startTime = Date.now();
          const animate = () => {
            const elapsed = Date.now() - startTime;
            const progress = Math.min(elapsed / duration, 1);
            const eased = 1 - Math.pow(1 - progress, 3);
            setCount(Math.floor(eased * safeEnd));
            if (progress < 1) requestAnimationFrame(animate);
          };
          animate();
        }
      },
      { threshold: 0.5 }
    );
    if (ref.current) observer.observe(ref.current);
    return () => observer.disconnect();
  }, [end, duration]);

  return (
    <span ref={ref}>
      {count}
      {suffix}
    </span>
  );
}

function statusBadge(s) {
  if (s === 'RESOLVED') return { label: 'Resolved', cls: 'bg-success/10 text-success' };
  if (s === 'IN_PROGRESS') return { label: 'In Progress', cls: 'bg-warning/10 text-warning' };
  if (s === 'OPEN') return { label: 'Open', cls: 'bg-muted text-muted-foreground' };
  return { label: s, cls: 'bg-muted text-muted-foreground' };
}

function isStatsPayload(d) {
  return (
    d &&
    typeof d.total === 'number' &&
    typeof d.resolved === 'number' &&
    typeof d.in_progress === 'number'
  );
}

export default function DashboardSection({ refreshTrigger = 0 }) {
  const [rows, setRows] = useState([]);
  const [stats, setStats] = useState(EMPTY_STATS);
  const [loadError, setLoadError] = useState('');
  const [lightboxUrl, setLightboxUrl] = useState(null);
  const [detailId, setDetailId] = useState(null);
  const [detail, setDetail] = useState(null);
  const [detailLoading, setDetailLoading] = useState(false);

  const loadAll = useCallback(async () => {
    setLoadError('');
    try {
      const [sRes, lRes] = await Promise.all([
        fetch(`${API_BASE}/complaints/stats/`),
        fetch(`${API_BASE}/complaints/?page_size=100`),
      ]);
      const sData = await sRes.json().catch(() => ({}));
      const lData = await lRes.json().catch(() => ({}));

      if (!sRes.ok) {
        setLoadError(
          typeof sData.detail === 'string'
            ? sData.detail
            : `Stats failed (${sRes.status}). Is Django running on port 8000?`
        );
        setStats(EMPTY_STATS);
      } else if (isStatsPayload(sData)) {
        setStats({
          total: sData.total,
          resolved: sData.resolved,
          in_progress: sData.in_progress,
          duplicates: sData.duplicates ?? 0,
          resolution_rate_percent: sData.resolution_rate_percent ?? 0,
        });
      } else {
        setLoadError('Unexpected stats response from server.');
        setStats(EMPTY_STATS);
      }

      if (lRes.ok && Array.isArray(lData.results)) {
        setRows(lData.results);
      } else {
        setRows([]);
        if (!lRes.ok) {
          setLoadError((prev) =>
            prev ||
            `List failed (${lRes.status}). Check API at ${API_BASE}/complaints/`
          );
        }
      }
    } catch (e) {
      setLoadError(
        `Cannot reach API (${API_BASE}). Start Django: python manage.py runserver`
      );
      setStats(EMPTY_STATS);
      setRows([]);
    }
  }, []);

  useEffect(() => {
    loadAll();
  }, [loadAll, refreshTrigger]);

  useEffect(() => {
    if (!detailId) {
      setDetail(null);
      return;
    }
    let cancelled = false;
    setDetailLoading(true);
    setDetail(null);
    fetch(`${API_BASE}/complaint/${detailId}/`)
      .then(async (r) => {
        const data = await r.json();
        if (cancelled) return;
        if (!r.ok) {
          setDetail({ error: data.error || data.detail || `HTTP ${r.status}` });
        } else {
          setDetail(data);
        }
      })
      .catch(() => {
        if (!cancelled) setDetail({ error: 'Network error loading complaint.' });
      })
      .finally(() => {
        if (!cancelled) setDetailLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, [detailId]);

  const statCards = [
    {
      icon: FileText,
      label: 'Total Complaints',
      value: stats.total,
      suffix: '',
      color: 'bg-primary/10 text-primary',
    },
    {
      icon: CheckCircle,
      label: 'Resolved',
      value: stats.resolved,
      suffix: '',
      color: 'bg-success/10 text-success',
    },
    {
      icon: Clock,
      label: 'In Progress',
      value: stats.in_progress,
      suffix: '',
      color: 'bg-warning/10 text-warning',
    },
    {
      icon: AlertTriangle,
      label: 'Flagged duplicates',
      value: stats.duplicates,
      suffix: '',
      color: 'bg-destructive/10 text-destructive',
    },
    {
      icon: TrendingUp,
      label: 'Resolution rate',
      value: stats.resolution_rate_percent,
      suffix: '%',
      color: 'bg-secondary/10 text-secondary',
    },
    {
      icon: Users,
      label: 'Demo active users',
      value: 3400,
      suffix: '+',
      color: 'bg-accent/10 text-accent',
    },
  ];

  return (
    <section id="dashboard" className="py-24 bg-background">
      <div className="container mx-auto px-6">
        <ScrollReveal>
          <div className="text-center mb-16">
            <span className="text-primary text-sm font-semibold tracking-wider uppercase">
              Live Overview
            </span>
            <h2 className="font-heading text-4xl md:text-5xl font-bold mt-3">
              Real-Time <span className="gradient-text">Dashboard</span>
            </h2>
            <p className="text-muted-foreground mt-4 max-w-xl mx-auto">
              All numbers come from the database via the API (refresh the page to reload).
            </p>
            {loadError && (
              <p className="mt-4 text-sm text-destructive max-w-xl mx-auto">{loadError}</p>
            )}
          </div>
        </ScrollReveal>

        <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4 mb-12">
          {statCards.map((stat, i) => (
            <ScrollReveal key={stat.label} delay={i * 100}>
              <div className="glass-card rounded-2xl p-5 text-center hover-lift group cursor-default">
                <div
                  className={`w-12 h-12 rounded-xl ${stat.color} flex items-center justify-center mx-auto mb-3 group-hover:scale-110 transition-transform duration-300`}
                >
                  <stat.icon className="w-6 h-6" />
                </div>
                <p className="font-heading text-2xl font-bold text-foreground">
                  <CountUp end={stat.value} suffix={stat.suffix} />
                </p>
                <p className="text-xs text-muted-foreground mt-1">{stat.label}</p>
              </div>
            </ScrollReveal>
          ))}
        </div>

        <ScrollReveal delay={200}>
          <div className="glass-card rounded-2xl p-6 overflow-x-auto">
            <div className="flex items-center justify-between mb-4 gap-2">
              <h3 className="font-heading text-lg font-semibold">Recent Complaints</h3>
              <button
                type="button"
                onClick={loadAll}
                className="text-xs font-medium text-primary hover:underline"
              >
                Refresh from DB
              </button>
            </div>
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-border">
                  <th className="text-left py-3 px-2 text-muted-foreground font-medium w-12">Photo</th>
                  <th className="text-left py-3 px-4 text-muted-foreground font-medium">ID</th>
                  <th className="text-left py-3 px-4 text-muted-foreground font-medium">Title</th>
                  <th className="text-left py-3 px-4 text-muted-foreground font-medium">Category</th>
                  <th className="text-left py-3 px-4 text-muted-foreground font-medium">Duplicate</th>
                  <th className="text-left py-3 px-4 text-muted-foreground font-medium">Dup score</th>
                  <th className="text-left py-3 px-4 text-muted-foreground font-medium">AI conf.</th>
                  <th className="text-left py-3 px-4 text-muted-foreground font-medium">Status</th>
                </tr>
              </thead>
              <tbody>
                {rows.length === 0 ? (
                  <tr>
                    <td colSpan={8} className="py-8 text-center text-muted-foreground">
                      No complaints in the database yet. File one below, or run{' '}
                      <code className="text-xs bg-muted px-1 rounded">python manage.py seed_complaints</code>
                      .
                    </td>
                  </tr>
                ) : (
                  rows.map((c) => {
                    const b = statusBadge(c.status);
                    return (
                      <tr
                        key={c.id}
                        role="button"
                        tabIndex={0}
                        onClick={() => setDetailId(c.id)}
                        onKeyDown={(e) => e.key === 'Enter' && setDetailId(c.id)}
                        className="border-b border-border/50 hover:bg-muted/50 transition-colors cursor-pointer"
                      >
                        <td className="py-2 px-2" onClick={(e) => e.stopPropagation()}>
                          {c.has_image && c.image_url ? (
                            <button
                              type="button"
                              title="View image"
                              onClick={(e) => {
                                e.stopPropagation();
                                setLightboxUrl(c.image_url);
                              }}
                              className="inline-flex h-9 w-9 items-center justify-center rounded-lg border border-border bg-muted/50 text-primary hover:bg-primary/10 transition-colors"
                            >
                              <ImageIcon className="w-4 h-4" />
                            </button>
                          ) : (
                            <span
                              className="inline-flex h-9 w-9 items-center justify-center text-muted-foreground/40"
                              title="No image"
                            >
                              —
                            </span>
                          )}
                        </td>
                        <td className="py-3 px-4 font-mono text-primary font-medium text-xs">
                          {String(c.id).slice(0, 8)}…
                        </td>
                        <td className="py-3 px-4 text-foreground max-w-xs truncate">{c.title}</td>
                        <td className="py-3 px-4">
                          <span className="px-3 py-1 rounded-full bg-primary/10 text-primary text-xs font-medium">
                            {c.category}
                          </span>
                        </td>
                        <td className="py-3 px-4 text-muted-foreground">
                          {c.is_duplicate ? 'Yes' : 'No'}
                        </td>
                        <td className="py-3 px-4 text-foreground font-mono text-xs">
                          {(c.duplicate_probability ?? 0).toFixed(2)}
                        </td>
                        <td className="py-3 px-4 text-foreground font-mono text-xs">
                          {((c.ai_confidence ?? 0) * 100).toFixed(0)}%
                        </td>
                        <td className="py-3 px-4">
                          <span className={`px-3 py-1 rounded-full text-xs font-medium ${b.cls}`}>
                            {b.label}
                          </span>
                        </td>
                      </tr>
                    );
                  })
                )}
              </tbody>
            </table>
          </div>
        </ScrollReveal>
      </div>

      {lightboxUrl && (
        <div
          role="dialog"
          aria-modal="true"
          className="fixed inset-0 z-[100] flex items-center justify-center bg-black/70 p-4 backdrop-blur-sm"
          onClick={() => setLightboxUrl(null)}
        >
          <button
            type="button"
            className="absolute top-4 right-4 z-[101] rounded-full bg-background px-3 py-1.5 text-sm font-medium shadow-md hover:bg-muted"
            onClick={(e) => {
              e.stopPropagation();
              setLightboxUrl(null);
            }}
          >
            Close
          </button>
          <img
            src={lightboxUrl}
            alt="Complaint evidence"
            className="max-h-[85vh] max-w-full rounded-lg object-contain shadow-2xl"
            onClick={(e) => e.stopPropagation()}
          />
        </div>
      )}

      {detailId && (
        <div
          role="dialog"
          aria-modal="true"
          className="fixed inset-0 z-[99] flex items-center justify-center bg-black/50 p-4"
          onClick={() => setDetailId(null)}
        >
          <div
            className="max-h-[90vh] w-full max-w-2xl overflow-y-auto rounded-2xl bg-card border border-border p-6 shadow-xl"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex justify-between items-start gap-4 mb-4">
              <h3 className="font-heading text-xl font-semibold text-foreground">Complaint detail</h3>
              <button
                type="button"
                className="text-sm text-muted-foreground hover:text-foreground"
                onClick={() => setDetailId(null)}
              >
                Close
              </button>
            </div>
            {detailLoading && (
              <div className="flex justify-center py-12 text-muted-foreground">
                <Loader2 className="w-8 h-8 animate-spin" />
              </div>
            )}
            {!detailLoading && detail && !detail.error && (
              <div className="space-y-4 text-sm">
                <p>
                  <span className="text-muted-foreground">ID:</span>{' '}
                  <span className="font-mono text-xs">{detail.id}</span>
                </p>
                <p>
                  <span className="text-muted-foreground">Title:</span> {detail.title}
                </p>
                <p>
                  <span className="text-muted-foreground">Status:</span> {detail.status_display || detail.status}
                </p>
                <p>
                  <span className="text-muted-foreground">Category:</span> {detail.category}
                </p>
                <p className="whitespace-pre-wrap">
                  <span className="text-muted-foreground">Description:</span>
                  <br />
                  {detail.description}
                </p>
                {detail.image_url && (
                  <div>
                    <p className="text-muted-foreground mb-2">Evidence</p>
                    <button
                      type="button"
                      onClick={() => setLightboxUrl(detail.image_url)}
                      className="rounded-lg border border-border overflow-hidden max-w-md hover:opacity-95"
                    >
                      <img
                        src={detail.image_url}
                        alt="Evidence"
                        className="w-full max-h-64 object-contain bg-muted/30"
                      />
                    </button>
                    <p className="text-xs text-muted-foreground mt-1">Click to open larger</p>
                  </div>
                )}
                <pre className="text-xs whitespace-pre-wrap bg-muted/50 rounded-lg p-3 max-h-48 overflow-y-auto">
                  {detail.work_order}
                </pre>
              </div>
            )}
            {!detailLoading && detail && detail.error && (
              <p className="text-destructive">{detail.error}</p>
            )}
          </div>
        </div>
      )}
    </section>
  );
}
