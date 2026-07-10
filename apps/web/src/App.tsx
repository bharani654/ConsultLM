import { FormEvent, useEffect, useMemo, useState } from "react";
import type { Session } from "@supabase/supabase-js";
import { isSupabaseAuthConfigured, supabase } from "./supabaseClient";

type ConfidenceScores = {
  sentiment?: number | null;
  emotion?: number | null;
  topic?: number | null;
};

type Prediction = {
  sentiment: string;
  emotion: string;
  topic: string;
  confidence_scores?: ConfidenceScores | null;
  issue_category: string;
  responsible_department: string;
  priority: string;
  severity: string;
  suggested_action: string;
  ai_summary: string;
  escalation_level: string;
  estimated_resolution_time: string;
};

type HistoryRecord = Prediction & {
  comment: string;
  created_at: string;
};

type HistoryResponse = {
  records: HistoryRecord[];
  configured: boolean;
  error?: string | null;
};

const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL ?? "http://127.0.0.1:8000").replace(
  /\/$/,
  ""
);

const exampleComment =
  "The clinic appointment system is helpful, but evening slots are still too limited for working families.";

function formatConfidence(value?: number | null) {
  if (typeof value !== "number" || Number.isNaN(value)) {
    return "Not available";
  }

  return `${Math.round(value * 100)}%`;
}

function badgeClass(value: string) {
  const normalized = value.toLowerCase();
  if (normalized === "critical") {
    return "border-red-200 bg-red-50 text-red-800";
  }
  if (normalized === "high" || normalized === "major") {
    return "border-orange-200 bg-orange-50 text-orange-800";
  }
  if (normalized === "medium" || normalized === "moderate") {
    return "border-blue-200 bg-blue-50 text-blue-800";
  }
  return "border-green-200 bg-green-50 text-green-800";
}

function departmentIcon(department: string) {
  const normalized = department.toLowerCase();
  if (normalized.includes("health")) return "HD";
  if (normalized.includes("transport")) return "TD";
  if (normalized.includes("education")) return "ED";
  if (normalized.includes("welfare")) return "SW";
  if (normalized.includes("public")) return "PS";
  return "GA";
}

function App() {
  const [session, setSession] = useState<Session | null>(null);
  const [isAuthLoading, setIsAuthLoading] = useState(true);
  const [comment, setComment] = useState(exampleComment);
  const [prediction, setPrediction] = useState<Prediction | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [history, setHistory] = useState<HistoryRecord[]>([]);
  const [isHistoryLoading, setIsHistoryLoading] = useState(false);
  const [historyError, setHistoryError] = useState<string | null>(null);
  const [historyConfigured, setHistoryConfigured] = useState(true);

  const trimmedComment = useMemo(() => comment.trim(), [comment]);
  const canAnalyze = trimmedComment.length > 0 && !isLoading;
  const accessToken = session?.access_token;

  async function getCurrentAccessToken() {
    const {
      data: { session: currentSession }
    } = await supabase.auth.getSession();
    if (currentSession?.access_token !== session?.access_token) {
      setSession(currentSession);
    }
    return currentSession?.access_token ?? null;
  }

  async function loadHistory() {
    setIsHistoryLoading(true);
    setHistoryError(null);

    try {
      const currentAccessToken = await getCurrentAccessToken();
      if (!currentAccessToken) {
        setHistory([]);
        setHistoryConfigured(false);
        setHistoryError("Login is required before history can be refreshed.");
        return;
      }

      const response = await fetch(`${API_BASE_URL}/history?limit=10`, {
        method: "GET",
        cache: "no-store",
        headers: {
          Authorization: `Bearer ${currentAccessToken}`
        }
      });

      if (!response.ok) {
        const payload = await response.json().catch(() => null);
        const detail =
          typeof payload?.detail === "string" ? payload.detail : "Could not load prediction history.";
        throw new Error(detail);
      }

      const payload = (await response.json()) as HistoryResponse;
      setHistory(Array.isArray(payload.records) ? payload.records : []);
      setHistoryConfigured(Boolean(payload.configured));
      if (payload.error) {
        setHistoryError(`History fetch failed: ${payload.error}`);
      }
    } catch (requestError) {
      const message =
        requestError instanceof Error ? requestError.message : "Unable to load prediction history.";
      setHistory([]);
      setHistoryError(message);
    } finally {
      setIsHistoryLoading(false);
    }
  }

  useEffect(() => {
    let isMounted = true;

    async function loadSession() {
      const { data } = await supabase.auth.getSession();
      if (isMounted) {
        setSession(data.session);
        setIsAuthLoading(false);
      }
    }

    void loadSession();

    const {
      data: { subscription }
    } = supabase.auth.onAuthStateChange((_event, nextSession) => {
      setSession(nextSession);
      setPrediction(null);
      setError(null);
    });

    return () => {
      isMounted = false;
      subscription.unsubscribe();
    };
  }, []);

  useEffect(() => {
    void loadHistory();
  }, [accessToken]);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    if (!trimmedComment) {
      setError("Enter a consultation comment before analyzing.");
      setPrediction(null);
      return;
    }

    setIsLoading(true);
    setError(null);
    setPrediction(null);

    try {
      const response = await fetch(`${API_BASE_URL}/predict`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${accessToken}`
        },
        body: JSON.stringify({ comment: trimmedComment })
      });

      if (!response.ok) {
        const payload = await response.json().catch(() => null);
        const detail = typeof payload?.detail === "string" ? payload.detail : "Prediction request failed.";
        throw new Error(detail);
      }

      const payload = (await response.json()) as Prediction;
      setPrediction(payload);
      void loadHistory();
    } catch (requestError) {
      const message =
        requestError instanceof Error
          ? requestError.message
          : "Unable to reach the ConsultLM API.";
      setError(message);
    } finally {
      setIsLoading(false);
    }
  }

  async function handleLogout() {
    await supabase.auth.signOut();
    setSession(null);
    setPrediction(null);
    setHistory([]);
  }

  if (isAuthLoading) {
    return (
      <main className="flex min-h-screen items-center justify-center bg-slate-50 px-5 text-civic-ink">
        <div className="rounded-md border border-civic-line bg-white p-6 text-sm text-civic-muted shadow-sm">
          Loading secure workspace.
        </div>
      </main>
    );
  }

  if (!session) {
    return <AuthPage />;
  }

  return (
    <main className="min-h-screen bg-slate-50 text-civic-ink">
      <div className="mx-auto flex min-h-screen w-full max-w-6xl flex-col px-5 py-6 sm:px-8">
        <header className="flex flex-col gap-3 border-b border-civic-line pb-5 sm:flex-row sm:items-end sm:justify-between">
          <div>
            <p className="text-sm font-semibold uppercase tracking-wide text-civic-teal">
              E-consultation analysis
            </p>
            <h1 className="mt-1 text-3xl font-semibold text-civic-ink">ConsultLM</h1>
          </div>
          <div className="text-sm text-civic-muted">
            Signed in as <span className="font-medium text-civic-ink">{session.user.email}</span>
          </div>
          <button
            type="button"
            onClick={() => void handleLogout()}
            className="inline-flex min-h-10 items-center justify-center rounded-md border border-civic-line bg-white px-4 py-2 text-sm font-semibold text-civic-ink shadow-sm transition hover:bg-civic-panel"
          >
            Logout
          </button>
        </header>

        <section className="grid flex-1 gap-6 py-6 lg:grid-cols-[minmax(0,1.25fr)_minmax(320px,0.75fr)]">
          <form className="flex flex-col gap-4" onSubmit={handleSubmit}>
            <label htmlFor="comment" className="text-sm font-semibold text-civic-ink">
              Consultation comment
            </label>
            <textarea
              id="comment"
              value={comment}
              onChange={(event) => setComment(event.target.value)}
              className="min-h-[300px] resize-y rounded-md border border-civic-line bg-white p-4 text-base leading-7 text-civic-ink shadow-sm outline-none transition focus:border-civic-teal focus:ring-4 focus:ring-teal-100"
              placeholder="Paste a consultation comment here..."
              maxLength={5000}
            />
            <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
              <p className="text-sm text-civic-muted">{trimmedComment.length} / 5000 characters</p>
              <button
                type="submit"
                disabled={!canAnalyze}
                className="inline-flex min-h-11 items-center justify-center rounded-md bg-civic-teal px-5 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-teal-800 disabled:cursor-not-allowed disabled:bg-slate-300 disabled:text-slate-600"
              >
                {isLoading ? "Analyzing..." : "Analyze"}
              </button>
            </div>
          </form>

          <aside className="flex flex-col gap-4">
            <section className="rounded-md border border-civic-line bg-white p-5 shadow-sm">
              <h2 className="text-lg font-semibold text-civic-ink">Decision support result</h2>
              <div className="mt-4">
                {isLoading && (
                  <div className="rounded-md border border-blue-200 bg-blue-50 p-4 text-sm text-blue-900">
                    Analyzing the comment with the local ConsultLM API.
                  </div>
                )}

                {error && (
                  <div className="rounded-md border border-red-200 bg-red-50 p-4 text-sm text-red-900">
                    {error}
                  </div>
                )}

                {!isLoading && !error && !prediction && (
                  <div className="rounded-md border border-civic-line bg-civic-panel p-4 text-sm text-civic-muted">
                    Results will appear here after analysis.
                  </div>
                )}

                {prediction && <PredictionSummary prediction={prediction} />}
              </div>
            </section>
          </aside>
        </section>

        <section className="border-t border-civic-line py-6">
          <div className="mb-4 flex flex-col gap-2 sm:flex-row sm:items-end sm:justify-between">
            <div>
              <h2 className="text-xl font-semibold text-civic-ink">Recent analysis history</h2>
              <p className="mt-1 text-sm text-civic-muted">
                Latest saved predictions for your account.
              </p>
            </div>
            <button
              type="button"
              onClick={() => void loadHistory()}
              disabled={isHistoryLoading}
              className="inline-flex min-h-10 items-center justify-center rounded-md border border-civic-line bg-white px-4 py-2 text-sm font-semibold text-civic-ink shadow-sm transition hover:bg-civic-panel disabled:cursor-not-allowed disabled:text-civic-muted"
            >
              {isHistoryLoading ? "Refreshing..." : "Refresh"}
            </button>
          </div>

          <HistoryPanel
            records={history}
            isLoading={isHistoryLoading}
            error={historyError}
            configured={historyConfigured}
          />
        </section>
      </div>
    </main>
  );
}

function AuthPage() {
  const [mode, setMode] = useState<"login" | "signup">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  function switchMode(nextMode: "login" | "signup") {
    setMode(nextMode);
    setMessage(null);
    setError(null);
  }

  async function handleAuthSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setMessage(null);
    setError(null);

    if (!isSupabaseAuthConfigured) {
      setError("Supabase Auth is not configured. Set VITE_SUPABASE_URL and VITE_SUPABASE_ANON_KEY.");
      return;
    }

    setIsSubmitting(true);

    try {
      const result =
        mode === "login"
          ? await supabase.auth.signInWithPassword({ email, password })
          : await supabase.auth.signUp({ email, password });

      if (result.error) {
        throw result.error;
      }

      if (mode === "signup" && !result.data.session) {
        setMessage("Signup created. Check your email if confirmation is enabled.");
      }
    } catch (authError) {
      const text = authError instanceof Error ? authError.message : "Authentication failed.";
      setError(text);
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <main className="flex min-h-screen items-center justify-center bg-slate-50 px-5 py-8 text-civic-ink">
      <section className="w-full max-w-md rounded-md border border-civic-line bg-white p-6 shadow-sm">
        <p className="text-sm font-semibold uppercase tracking-wide text-civic-teal">ConsultLM secure access</p>
        <h1 className="mt-2 text-2xl font-semibold text-civic-ink">
          {mode === "login" ? "Login" : "Create account"}
        </h1>

        <div className="mt-5 grid grid-cols-2 rounded-md border border-civic-line bg-civic-panel p-1">
          <button
            type="button"
            onClick={() => switchMode("login")}
            className={`rounded px-3 py-2 text-sm font-semibold ${
              mode === "login" ? "bg-white text-civic-ink shadow-sm" : "text-civic-muted"
            }`}
          >
            Login
          </button>
          <button
            type="button"
            onClick={() => switchMode("signup")}
            className={`rounded px-3 py-2 text-sm font-semibold ${
              mode === "signup" ? "bg-white text-civic-ink shadow-sm" : "text-civic-muted"
            }`}
          >
            Signup
          </button>
        </div>

        <form className="mt-5 space-y-4" onSubmit={handleAuthSubmit}>
          <label className="block text-sm font-semibold text-civic-ink" htmlFor="email">
            Email
          </label>
          <input
            id="email"
            type="email"
            value={email}
            onChange={(event) => setEmail(event.target.value)}
            className="min-h-11 w-full rounded-md border border-civic-line px-3 text-sm outline-none transition focus:border-civic-teal focus:ring-4 focus:ring-teal-100"
            required
          />

          <label className="block text-sm font-semibold text-civic-ink" htmlFor="password">
            Password
          </label>
          <input
            id="password"
            type="password"
            value={password}
            onChange={(event) => setPassword(event.target.value)}
            className="min-h-11 w-full rounded-md border border-civic-line px-3 text-sm outline-none transition focus:border-civic-teal focus:ring-4 focus:ring-teal-100"
            minLength={6}
            required
          />

          {message && (
            <div className="rounded-md border border-blue-200 bg-blue-50 p-3 text-sm text-blue-900">
              {message}
            </div>
          )}
          {error && (
            <div className="rounded-md border border-red-200 bg-red-50 p-3 text-sm text-red-900">
              {error}
            </div>
          )}

          <button
            type="submit"
            disabled={isSubmitting}
            className="inline-flex min-h-11 w-full items-center justify-center rounded-md bg-civic-teal px-5 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-teal-800 disabled:cursor-not-allowed disabled:bg-slate-300 disabled:text-slate-600"
          >
            {isSubmitting ? "Please wait..." : mode === "login" ? "Login" : "Create account"}
          </button>
        </form>
      </section>
    </main>
  );
}

function PredictionSummary({ prediction }: { prediction: Prediction }) {
  const analysisRows = [
    {
      label: "Sentiment",
      value: prediction.sentiment,
      confidence: formatConfidence(prediction.confidence_scores?.sentiment)
    },
    {
      label: "Emotion",
      value: prediction.emotion,
      confidence: formatConfidence(prediction.confidence_scores?.emotion)
    },
    {
      label: "Topic",
      value: prediction.topic,
      confidence: formatConfidence(prediction.confidence_scores?.topic)
    }
  ];

  return (
    <div className="space-y-4">
      <div className="rounded-md border border-civic-line bg-civic-panel p-4">
        <div className="flex items-start justify-between gap-3">
          <div>
            <p className="text-xs font-semibold uppercase tracking-wide text-civic-muted">Issue category</p>
            <p className="mt-1 text-xl font-semibold text-civic-ink">{prediction.issue_category}</p>
          </div>
          <span className={`rounded-md border px-2.5 py-1 text-xs font-semibold ${badgeClass(prediction.priority)}`}>
            {prediction.priority}
          </span>
        </div>
      </div>

      <div className="grid gap-3 sm:grid-cols-2">
        <DepartmentField department={prediction.responsible_department} />
        <BadgeField label="Severity" value={prediction.severity} />
        <DecisionField label="Escalation" value={prediction.escalation_level} />
        <DecisionField label="Estimated resolution" value={prediction.estimated_resolution_time} />
      </div>

      <div className="rounded-md border border-blue-200 bg-blue-50 p-4">
        <p className="text-xs font-semibold uppercase tracking-wide text-blue-900">Summary</p>
        <p className="mt-1 text-sm leading-6 text-blue-950">{prediction.ai_summary}</p>
      </div>

      <div className="rounded-md border border-green-200 bg-green-50 p-4">
        <p className="text-xs font-semibold uppercase tracking-wide text-green-900">Suggested action</p>
        <p className="mt-1 text-sm leading-6 text-green-950">{prediction.suggested_action}</p>
      </div>

      <details className="rounded-md border border-civic-line bg-white p-4">
        <summary className="cursor-pointer text-sm font-semibold text-civic-ink">
          AI analysis details
        </summary>
        <div className="mt-3 grid gap-3">
          {analysisRows.map((row) => (
            <div key={row.label} className="rounded-md border border-civic-line bg-civic-panel p-3">
              <div className="flex items-start justify-between gap-3">
                <div>
                  <p className="text-xs font-semibold uppercase tracking-wide text-civic-muted">
                    {row.label}
                  </p>
                  <p className="mt-1 text-sm font-semibold capitalize text-civic-ink">{row.value}</p>
                </div>
                <div className="text-right">
                  <p className="text-xs text-civic-muted">Confidence</p>
                  <p className="text-sm font-semibold text-civic-blue">{row.confidence}</p>
                </div>
              </div>
            </div>
          ))}
        </div>
      </details>
    </div>
  );
}

function DecisionField({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-md border border-civic-line bg-white p-3">
      <p className="text-xs font-semibold uppercase tracking-wide text-civic-muted">{label}</p>
      <p className="mt-1 text-sm font-semibold text-civic-ink">{value}</p>
    </div>
  );
}

function DepartmentField({ department }: { department: string }) {
  return (
    <div className="rounded-md border border-civic-line bg-white p-3">
      <p className="text-xs font-semibold uppercase tracking-wide text-civic-muted">Department</p>
      <div className="mt-2 flex items-center gap-2">
        <span className="inline-flex h-8 w-8 shrink-0 items-center justify-center rounded-md bg-civic-teal text-xs font-bold text-white">
          {departmentIcon(department)}
        </span>
        <p className="text-sm font-semibold text-civic-ink">{department}</p>
      </div>
    </div>
  );
}

function BadgeField({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-md border border-civic-line bg-white p-3">
      <p className="text-xs font-semibold uppercase tracking-wide text-civic-muted">{label}</p>
      <span className={`mt-2 inline-flex rounded-md border px-2.5 py-1 text-xs font-semibold ${badgeClass(value)}`}>
        {value}
      </span>
    </div>
  );
}

function HistoryPanel({
  records,
  isLoading,
  error,
  configured
}: {
  records: HistoryRecord[];
  isLoading: boolean;
  error: string | null;
  configured: boolean;
}) {
  if (isLoading && records.length === 0) {
    return (
      <div className="rounded-md border border-blue-200 bg-blue-50 p-4 text-sm text-blue-900">
        Loading recent analysis history.
      </div>
    );
  }

  if (error) {
    return (
      <div className="rounded-md border border-red-200 bg-red-50 p-4 text-sm text-red-900">
        {error}
      </div>
    );
  }

  if (!configured) {
    return (
      <div className="rounded-md border border-amber-200 bg-amber-50 p-4 text-sm text-amber-950">
        Supabase is not configured for this API session, so no history can be loaded.
      </div>
    );
  }

  if (records.length === 0) {
    return (
      <div className="rounded-md border border-civic-line bg-white p-4 text-sm text-civic-muted">
        No saved predictions yet.
      </div>
    );
  }

  return (
    <div className="space-y-3">
      {records.map((record) => (
        <details
          key={`${record.created_at}-${record.comment}`}
          className="rounded-md border border-civic-line bg-white shadow-sm"
        >
          <summary className="cursor-pointer list-none px-4 py-4">
            <div className="grid gap-3 lg:grid-cols-[minmax(220px,1.4fr)_minmax(160px,0.8fr)_minmax(160px,0.8fr)_minmax(120px,0.55fr)_minmax(120px,0.55fr)] lg:items-start lg:gap-4">
              <p className="text-sm leading-6 text-civic-ink">{record.comment}</p>
              <HistoryText label="Issue" value={record.issue_category} />
              <DepartmentHistory department={record.responsible_department} />
              <div>
                <p className="text-xs font-semibold uppercase tracking-wide text-civic-muted lg:hidden">
                  Priority
                </p>
                <span className={`mt-1 inline-flex rounded-md border px-2.5 py-1 text-xs font-semibold ${badgeClass(record.priority)}`}>
                  {record.priority}
                </span>
              </div>
              <div>
                <p className="text-xs font-semibold uppercase tracking-wide text-civic-muted lg:hidden">
                  Created
                </p>
                <p className="mt-1 text-sm text-civic-muted">{formatDate(record.created_at)}</p>
              </div>
            </div>
          </summary>
          <div className="border-t border-civic-line px-4 py-4">
            <div className="grid gap-4 lg:grid-cols-2">
              <div className="rounded-md border border-blue-200 bg-blue-50 p-4">
                <p className="text-xs font-semibold uppercase tracking-wide text-blue-900">Summary</p>
                <p className="mt-1 text-sm leading-6 text-blue-950">{record.ai_summary}</p>
              </div>
              <div className="rounded-md border border-green-200 bg-green-50 p-4">
                <p className="text-xs font-semibold uppercase tracking-wide text-green-900">Recommendation</p>
                <p className="mt-1 text-sm leading-6 text-green-950">{record.suggested_action}</p>
              </div>
            </div>
            <div className="mt-4 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
              <BadgeField label="Severity" value={record.severity} />
              <DecisionField label="Escalation" value={record.escalation_level} />
              <DecisionField label="Estimated resolution" value={record.estimated_resolution_time} />
              <AiDetailsBlock record={record} />
            </div>
          </div>
        </details>
      ))}
    </div>
  );
}

function AiDetailsBlock({ record }: { record: HistoryRecord }) {
  return (
    <div className="rounded-md border border-civic-line bg-white p-3">
      <p className="text-xs font-semibold uppercase tracking-wide text-civic-muted">AI details</p>
      <p className="mt-1 text-sm font-semibold capitalize text-civic-ink">
        {record.sentiment} / {record.emotion} / {record.topic}
      </p>
      <p className="mt-1 text-xs text-civic-muted">
        S {formatConfidence(record.confidence_scores?.sentiment)} | E{" "}
        {formatConfidence(record.confidence_scores?.emotion)} | T{" "}
        {formatConfidence(record.confidence_scores?.topic)}
      </p>
    </div>
  );
}

function HistoryText({ label, value }: { label: string; value: string }) {
  return (
    <div>
      <p className="text-xs font-semibold uppercase tracking-wide text-civic-muted lg:hidden">{label}</p>
      <p className="mt-1 text-sm font-semibold text-civic-ink">{value}</p>
    </div>
  );
}

function DepartmentHistory({ department }: { department: string }) {
  return (
    <div>
      <p className="text-xs font-semibold uppercase tracking-wide text-civic-muted lg:hidden">Department</p>
      <div className="mt-1 flex items-center gap-2">
        <span className="inline-flex h-7 w-7 shrink-0 items-center justify-center rounded-md bg-civic-teal text-[11px] font-bold text-white">
          {departmentIcon(department)}
        </span>
        <p className="text-sm font-semibold text-civic-ink">{department}</p>
      </div>
    </div>
  );
}

function HistoryLabel({
  label,
  value,
  confidence
}: {
  label: string;
  value: string;
  confidence?: number | null;
}) {
  return (
    <div>
      <p className="text-xs font-semibold uppercase tracking-wide text-civic-muted lg:hidden">{label}</p>
      <p className="mt-1 text-sm font-semibold capitalize text-civic-ink">{value}</p>
      <p className="mt-1 text-xs text-civic-muted">{formatConfidence(confidence)}</p>
    </div>
  );
}

function formatDate(value: string) {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) {
    return value;
  }

  return date.toLocaleString();
}

export default App;
