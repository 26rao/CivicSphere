import { useState, useRef, useId } from 'react';
import { Button } from './ui/Button';
import ScrollReveal from './ScrollReveal';
import { Upload, Send, Loader2, CheckCircle, MapPin, Tag } from 'lucide-react';
import { API_BASE } from '../config';

const categories = [
  'Plumbing',
  'Electrical',
  'Sanitation',
  'Infrastructure',
  'Noise',
  'Security',
  'Other',
];

function buildPayload(description, location, category) {
  const fullDescription = [
    description.trim(),
    location.trim() ? `Location: ${location.trim()}` : '',
    category ? `Resident category hint: ${category}` : '',
  ]
    .filter(Boolean)
    .join('\n');

  let title = '';
  if (location.trim()) {
    title = `${location.trim()}: ${description.trim()}`.slice(0, 200);
  } else {
    title = description.trim().split('\n')[0].slice(0, 200);
  }
  if (title.length < 5) {
    title = `Civic complaint — ${description.trim().slice(0, 180)}`.slice(0, 200);
  }

  return { title, description: fullDescription };
}

export default function ComplaintForm({ onComplaintCreated }) {
  const fileInputId = useId();
  const [step, setStep] = useState(1);
  const [submitting, setSubmitting] = useState(false);
  const [submitted, setSubmitted] = useState(false);
  const [submitResult, setSubmitResult] = useState(null);
  const [error, setError] = useState('');
  const [description, setDescription] = useState('');
  const [category, setCategory] = useState('');
  const [location, setLocation] = useState('');
  const [dragOver, setDragOver] = useState(false);
  const [imageFile, setImageFile] = useState(null);
  const [dupHint, setDupHint] = useState(null);
  const [imgHint, setImgHint] = useState(null);
  const fileInputRef = useRef(null);

  const combinedText = `${description.trim()}. ${location.trim()}`.trim();

  const checkDuplicate = async () => {
    if (combinedText.length < 10) return;
    setError('');
    try {
      const res = await fetch(`${API_BASE}/validate/duplicate/`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: combinedText }),
      });
      const data = await res.json();
      setDupHint(data);
    } catch {
      setDupHint(null);
    }
  };

  const validateImageFile = async (file) => {
    if (!file) return;
    setError('');
    const fd = new FormData();
    fd.append('image', file);
    try {
      const res = await fetch(`${API_BASE}/validate/image/`, { method: 'POST', body: fd });
      const data = await res.json();
      setImgHint(data);
    } catch {
      setImgHint(null);
    }
  };

  const onFile = (file) => {
    if (!file || !file.type.startsWith('image/')) return;
    setImageFile(file);
    validateImageFile(file);
  };

  const handleSubmit = async () => {
    setError('');
    setSubmitting(true);
    try {
      const { title, description: desc } = buildPayload(description, location, category);
      const fd = new FormData();
      fd.append('title', title);
      fd.append('description', desc);
      if (imageFile) fd.append('image', imageFile);

      const res = await fetch(`${API_BASE}/complaint/`, { method: 'POST', body: fd });
      const data = await res.json();
      if (!res.ok) {
        setError(typeof data.errors === 'object' ? JSON.stringify(data.errors) : 'Submit failed');
        setSubmitting(false);
        return;
      }
      setSubmitResult(data);
      setSubmitted(true);
      onComplaintCreated?.();
    } catch {
      setError('Network error while submitting.');
    } finally {
      setSubmitting(false);
    }
  };

  if (submitted && submitResult) {
    return (
      <section id="complaint" className="py-24 bg-muted/30">
        <div className="container mx-auto px-6">
          <div className="max-w-2xl mx-auto text-center">
            <div className="w-20 h-20 rounded-full bg-success/10 flex items-center justify-center mx-auto mb-6 animate-pulse-glow">
              <CheckCircle className="w-10 h-10 text-success" />
            </div>
            <h2 className="font-heading text-3xl font-bold mb-3">Complaint Submitted!</h2>
            <p className="text-muted-foreground mb-2">
              Classified as{' '}
              <strong className="text-primary">{submitResult.category}</strong>
              {submitResult.category_display ? ` (${submitResult.category_display})` : ''}.
            </p>
            <p className="text-muted-foreground mb-2">
              Duplicate:{' '}
              <strong>{submitResult.is_duplicate ? 'Possible duplicate' : 'No duplicate'}</strong>
              {' · '}
              Similarity score:{' '}
              <strong className="text-foreground">
                {(submitResult.duplicate_probability ?? 0).toFixed(2)}
              </strong>
            </p>
            <p className="text-muted-foreground mb-2">
              Classifier confidence:{' '}
              <strong className="text-foreground">
                {((submitResult.ai_confidence ?? 0) * 100).toFixed(1)}%
              </strong>
            </p>
            <p className="text-muted-foreground mb-6">
              Assigned:{' '}
              <strong className="text-foreground">
                {submitResult.technician_name} — {submitResult.technician_type}
              </strong>
            </p>
            {submitResult.image_url && (
              <div className="mb-6 flex flex-col items-center gap-2">
                <p className="text-xs text-muted-foreground">Uploaded evidence</p>
                <img
                  src={submitResult.image_url}
                  alt="Evidence"
                  className="max-h-48 rounded-lg border border-border object-contain shadow-sm"
                />
              </div>
            )}
            <pre className="text-left glass-card rounded-xl p-4 text-xs overflow-x-auto whitespace-pre-wrap mb-6">
              {submitResult.work_order}
            </pre>
            <Button
              variant="hero"
              onClick={() => {
                setSubmitted(false);
                setSubmitResult(null);
                setStep(1);
                setDescription('');
                setCategory('');
                setLocation('');
                setImageFile(null);
                setDupHint(null);
                setImgHint(null);
                if (fileInputRef.current) fileInputRef.current.value = '';
              }}
            >
              Submit Another
            </Button>
          </div>
        </div>
      </section>
    );
  }

  return (
    <section id="complaint" className="py-24 bg-muted/30">
      <div className="container mx-auto px-6">
        <ScrollReveal>
          <div className="text-center mb-12">
            <span className="text-primary text-sm font-semibold tracking-wider uppercase">Submit</span>
            <h2 className="font-heading text-4xl md:text-5xl font-bold mt-3">
              File a <span className="gradient-text">Complaint</span>
            </h2>
            <p className="text-muted-foreground mt-4 max-w-xl mx-auto">
              AI classifies, checks duplicates, validates images, and generates a work order.
            </p>
          </div>
        </ScrollReveal>

        <ScrollReveal delay={100}>
          <div className="max-w-2xl mx-auto">
            <div className="flex items-center justify-center gap-2 mb-10">
              {[1, 2, 3].map((s) => (
                <div key={s} className="flex items-center gap-2">
                  <button
                    type="button"
                    onClick={() => setStep(s)}
                    className={`w-10 h-10 rounded-full flex items-center justify-center font-semibold text-sm transition-all duration-300 ${
                      step >= s
                        ? 'bg-primary text-primary-foreground shadow-md'
                        : 'bg-muted text-muted-foreground'
                    }`}
                  >
                    {s}
                  </button>
                  {s < 3 && (
                    <div
                      className={`w-16 h-1 rounded-full transition-all duration-500 ${
                        step > s ? 'bg-primary' : 'bg-muted'
                      }`}
                    />
                  )}
                </div>
              ))}
            </div>

            {error && (
              <div className="mb-4 rounded-lg border border-destructive/30 bg-destructive/10 px-4 py-2 text-sm text-destructive">
                {error}
              </div>
            )}

            <div className="glass-card rounded-2xl p-8">
              {step === 1 && (
                <div className="animate-slide-up">
                  <label className="block text-sm font-medium text-foreground mb-2">
                    Describe your complaint
                  </label>
                  <textarea
                    value={description}
                    onChange={(e) => setDescription(e.target.value)}
                    placeholder="e.g., Water leaking from the ceiling in Block A, 3rd floor corridor..."
                    className="w-full h-32 rounded-xl border border-border bg-background px-4 py-3 text-sm focus:ring-2 focus:ring-primary focus:border-transparent outline-none resize-none transition-all"
                  />
                  <div className="flex items-center gap-2 mt-3">
                    <MapPin className="w-4 h-4 text-muted-foreground shrink-0" />
                    <input
                      value={location}
                      onChange={(e) => setLocation(e.target.value)}
                      placeholder="Location (e.g., Block A, Floor 3)"
                      className="flex-1 rounded-xl border border-border bg-background px-4 py-2.5 text-sm focus:ring-2 focus:ring-primary focus:border-transparent outline-none transition-all"
                    />
                  </div>
                  <Button
                    variant="hero"
                    className="w-full mt-6"
                    type="button"
                    onClick={() => {
                      setStep(2);
                      checkDuplicate();
                    }}
                    disabled={description.trim().length < 10}
                  >
                    Next: Category
                  </Button>
                </div>
              )}

              {step === 2 && (
                <div className="animate-slide-up">
                  <label className="block text-sm font-medium text-foreground mb-2">
                    <Tag className="w-4 h-4 inline mr-1" />
                    Optional category hint
                  </label>
                  {dupHint && (
                    <p className="text-xs text-muted-foreground mb-4">
                      Duplicate check:{' '}
                      <strong className="text-primary">
                        {dupHint.is_duplicate ? 'Similar issue found' : 'Looks new'}
                      </strong>{' '}
                      (score {(dupHint.score ?? 0).toFixed(2)})
                    </p>
                  )}
                  <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
                    {categories.map((cat) => (
                      <button
                        type="button"
                        key={cat}
                        onClick={() => setCategory(cat)}
                        className={`p-3 rounded-xl text-sm font-medium transition-all duration-300 border ${
                          category === cat
                            ? 'bg-primary text-primary-foreground border-primary shadow-md scale-105'
                            : 'bg-background text-foreground border-border hover:border-primary/50 hover:bg-primary/5'
                        }`}
                      >
                        {cat}
                      </button>
                    ))}
                  </div>
                  <p className="text-xs text-muted-foreground mt-3">
                    Final routing uses the backend classifier; this is only a hint.
                  </p>
                  <div className="flex gap-3 mt-6">
                    <Button variant="outline" className="flex-1" type="button" onClick={() => setStep(1)}>
                      Back
                    </Button>
                    <Button variant="hero" className="flex-1" type="button" onClick={() => setStep(3)}>
                      Next: Image
                    </Button>
                  </div>
                </div>
              )}

              {step === 3 && (
                <div className="animate-slide-up">
                  <p className="block text-sm font-medium text-foreground mb-2">Upload evidence (optional)</p>
                  <input
                    id={fileInputId}
                    ref={fileInputRef}
                    type="file"
                    accept="image/*,.jpg,.jpeg,.png,.webp,.gif"
                    className="sr-only"
                    onChange={(e) => {
                      onFile(e.target.files?.[0]);
                    }}
                  />
                  <label
                    htmlFor={fileInputId}
                    onDragOver={(e) => {
                      e.preventDefault();
                      e.stopPropagation();
                      setDragOver(true);
                    }}
                    onDragLeave={(e) => {
                      e.preventDefault();
                      e.stopPropagation();
                      setDragOver(false);
                    }}
                    onDrop={(e) => {
                      e.preventDefault();
                      e.stopPropagation();
                      setDragOver(false);
                      const f = e.dataTransfer.files?.[0];
                      onFile(f);
                    }}
                    className={`block border-2 border-dashed rounded-2xl p-10 text-center transition-all duration-300 cursor-pointer ${
                      dragOver ? 'border-primary bg-primary/5 scale-[1.02]' : 'border-border hover:border-primary/50'
                    }`}
                  >
                    <Upload className="w-10 h-10 text-muted-foreground mx-auto mb-3 pointer-events-none" />
                    <p className="text-sm text-muted-foreground pointer-events-none">
                      Drag & drop or click to choose a photo
                    </p>
                    <p className="text-xs text-foreground font-medium mt-2">
                      {imageFile ? (
                        <>Selected: {imageFile.name}</>
                      ) : (
                        <span className="text-muted-foreground">No file selected</span>
                      )}
                    </p>
                    <p className="text-xs text-muted-foreground mt-1 pointer-events-none">
                      {imgHint
                        ? `Check: ${imgHint.label} · Valid: ${String(imgHint.valid)}`
                        : 'Server validates after upload'}
                    </p>
                  </label>
                  <div className="flex gap-3 mt-6">
                    <Button variant="outline" className="flex-1" type="button" onClick={() => setStep(2)}>
                      Back
                    </Button>
                    <Button
                      variant="hero"
                      className="flex-1"
                      type="button"
                      onClick={handleSubmit}
                      disabled={submitting}
                    >
                      {submitting ? (
                        <>
                          <Loader2 className="w-4 h-4 animate-spin" /> Processing…
                        </>
                      ) : (
                        <>
                          <Send className="w-4 h-4" /> Submit Complaint
                        </>
                      )}
                    </Button>
                  </div>
                </div>
              )}
            </div>
          </div>
        </ScrollReveal>
      </div>
    </section>
  );
}
