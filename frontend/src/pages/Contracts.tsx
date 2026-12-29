import { ArrowRight, Copy, FileUp } from "lucide-react";
import { useEffect, useMemo, useRef, useState } from "react";
import { toast } from "sonner";
import { usePortal } from "../components/PortalLayout";
import Stats from "../components/Stats";
import { Select } from "../components/ui/select";
import { correct, readPdf, review, show, type Finding, type Reader, type Review, type Setup, type Status } from "../lib/api";

type Outcome = { text: string; client: string; data?: Review; error?: string };
type Filter = "all" | Status;

const BADGE: Record<Status, [label: string, style: string]> = {
  met: ["Met", "bg-success-soft text-[#1c6140]"],
  gap: ["Gap", "bg-destructive-soft text-[#9b2c2c]"],
  advisor: ["Advisor", "bg-warning-soft text-[#8a4a12]"],
};

export default function Contracts() {
  const { setup, client, setClient } = usePortal();
  const [text, setText] = useState("");
  const [reader, setReader] = useState<Reader>("llm");
  const [busy, setBusy] = useState<"check" | "pdf">();
  const [outcome, setOutcome] = useState<Outcome>();

  // An outcome only counts for the exact text and client it was made from.
  const current = outcome?.text === text && outcome.client === client ? outcome : undefined;

  async function check() {
    setBusy("check");
    setOutcome(undefined);
    try {
      setOutcome({ text, client, data: await review(text, client, reader) });
    } catch (e) {
      setOutcome({ text, client, error: (e as Error).message });
    }
    setBusy(undefined);
  }

  async function openPdf(file?: File) {
    if (!file || busy) return;
    setBusy("pdf");
    try {
      setText((await readPdf(file)).text);
    } catch (e) {
      toast.error((e as Error).message);
    }
    setBusy(undefined);
  }

  return (
    <>
      <p className="eyebrow">Before you sign</p>
      <h1 className="page-title">Your <b>contracts.</b></h1>
      {current?.data ? (
        <Results text={text} client={client} setup={setup} data={current.data} onEdit={() => setOutcome(undefined)} />
      ) : (
        <section className="card mt-8" aria-label="Contract to check">
          <label
            className="flex cursor-pointer flex-col items-center gap-2 rounded-lg border border-dashed border-input px-4 py-7 text-center hover:bg-muted has-[:focus-visible]:outline has-[:focus-visible]:outline-2 has-[:focus-visible]:outline-ring"
            onDragOver={(e) => e.preventDefault()}
            onDrop={(e) => { e.preventDefault(); openPdf(e.dataTransfer.files[0]); }}
          >
            <span className="grid size-14 place-items-center rounded-lg bg-primary-soft text-primary"><FileUp className="size-7" aria-hidden /></span>
            <span className="text-sm font-semibold">{busy === "pdf" ? "Opening the PDF" : "Drop a PDF or browse"}</span>
            <span className="text-xs text-readable">Up to 20 MB. Scans will not work.</span>
            <input type="file" accept="application/pdf" className="sr-only" disabled={!!busy} onChange={(e) => { openPdf(e.target.files?.[0]); e.target.value = ""; }} />
          </label>

          <label htmlFor="contract" className="mt-6 block text-sm font-semibold">Or paste the contract text</label>
          <textarea
            id="contract" rows={10} value={text} readOnly={!!busy} onChange={(e) => setText(e.target.value)}
            className="mt-2 block w-full rounded-lg border border-input p-4 text-sm leading-6"
          />

          <p id="samples" className="mt-6 text-sm font-semibold">Or try a sample</p>
          <div role="group" aria-labelledby="samples" className="mt-2 flex flex-wrap gap-2">
            {setup.samples.map((s) => (
              <button key={s.id} className="btn-outline" disabled={!!busy} onClick={() => { setText(s.text); setClient(s.policy); }}>{s.title}</button>
            ))}
          </div>

          <div className="mt-8 flex flex-col gap-4 border-t pt-6 sm:flex-row sm:items-end sm:justify-between">
            <div>
              <p className="mb-2 text-xs font-medium text-readable">Reader</p>
              <Select
                label="Reader" className="w-56" value={reader} onChange={(v) => setReader(v as Reader)} disabled={!!busy}
                options={[{ value: "llm", label: "AI" }, { value: "rules", label: "Keyword, no key needed" }]}
              />
            </div>
            <button className="btn" disabled={!!busy || !text.trim()} onClick={check}>
              {busy === "check" ? "Reading the contract" : <>Check contract <ArrowRight className="size-4" aria-hidden /></>}
            </button>
          </div>
          <p className="mt-4 text-xs text-readable">Use made-up contracts only. The AI reader sends the text to Groq.</p>
          <p role="status" className="sr-only">{busy === "check" ? "Reading the contract" : ""}</p>
          {current?.error && <p role="alert" className="mt-4 rounded-lg bg-destructive-soft px-4 py-3 text-sm text-[#9b2c2c]">{current.error}</p>}
        </section>
      )}
    </>
  );
}

function headline(r: Review) {
  if (r.clear) return "Your policies meet everything in this contract";
  if (r.counts.gap) return `${r.counts.gap} ${r.counts.gap === 1 ? "gap" : "gaps"} to close before signing`;
  if (r.findings.length + r.unread.length + r.held.length) return "No gaps found, but an advisor needs to look";
  return "No insurance terms found";
}

/** Finds a quote whose spacing, case or curly quotes may differ from the contract. */
function locate(text: string, quote: string): [number, number] | undefined {
  const pattern = quote.trim().split(/\s+/)
    .map((w) => w.replace(/[.*+?^${}()|[\]\\]/g, "\\$&").replace(/['\u2019]/g, "['\u2019]").replace(/["\u201c\u201d]/g, '["\u201c\u201d]'))
    .join("\\s+");
  const m = pattern && new RegExp(pattern, "i").exec(text);
  return m ? [m.index, m.index + m[0].length] : undefined;
}

type ResultsProps = { text: string; client: string; setup: Setup; data: Review; onEdit: () => void };

function Results({ text, client, setup, data, onEdit }: ResultsProps) {
  const [filter, setFilter] = useState<Filter>("all");
  const [active, setActive] = useState<{ quote: string }>(); // a new object each click, so clicking again scrolls again
  const heading = useRef<HTMLHeadingElement>(null);
  const mark = useRef<HTMLElement>(null);
  const range = useMemo(() => active && locate(text, active.quote), [text, active]);

  useEffect(() => { heading.current?.focus(); }, []);
  // Braces matter: newer Chrome returns a promise here, which React would call as a cleanup.
  useEffect(() => { mark.current?.scrollIntoView({ block: "center" }); }, [range]);

  const { met, gap } = data.counts;
  const advisor = data.counts.advisor + data.unread.length + data.held.length;
  const pills: [Filter, string, number][] = [["all", "All", met + gap + advisor], ["gap", "Gaps", gap], ["advisor", "Advisor", advisor], ["met", "Met", met]];
  const shown = data.findings.filter((f) => filter === "all" || f.status === filter);
  const showLoose = filter === "all" || filter === "advisor";

  return (
    <>
      <div className="mt-6 flex flex-wrap items-center justify-between gap-4">
        <h2 ref={heading} tabIndex={-1} className="text-[19px] font-bold">{headline(data)}</h2>
        <button className="btn-outline" onClick={onEdit}>Edit or change contract</button>
      </div>
      <Stats items={[
        { label: "Met", value: met, caption: "On the policy" },
        { label: "Gaps", value: gap, caption: "Ask the carrier" },
        { label: "For an advisor", value: advisor, caption: "Needs a person" },
      ]} />

      <div role="group" aria-label="Filter findings" className="mt-6 flex flex-wrap gap-2">
        {pills.map(([id, label, n]) => (
          <button key={id} aria-pressed={filter === id} onClick={() => setFilter(id)}
            className={`h-9 rounded-full border px-4 text-[13px] font-medium ${filter === id ? "bg-muted" : "border-transparent text-readable hover:bg-muted"}`}>
            {label} <span className="ml-1 text-readable">{n}</span>
          </button>
        ))}
      </div>

      <div className="mt-6 grid items-start gap-6 xl:grid-cols-2">
        <section aria-label="Contract text" tabIndex={0} className="max-h-[50vh] overflow-y-auto whitespace-pre-wrap break-words rounded-lg border p-5 text-sm leading-7 sm:p-8 xl:sticky xl:top-6 xl:max-h-[calc(100vh-48px)]">
          {range ? (
            <>{text.slice(0, range[0])}<mark ref={mark} className="rounded bg-[#ffe9a3] text-foreground">{text.slice(...range)}</mark>{text.slice(range[1])}</>
          ) : text}
        </section>

        <div className="min-w-0 space-y-4">
          {shown.map((f) => (
            <FindingCard key={f.key} f={f} kind={setup.labels[f.key]?.[0]} onShow={locate(text, f.quote) && (() => setActive({ quote: f.quote }))}
              onCorrect={(status) => correct(text, client, f.key, status).then(() => toast.success("Saved as a test case"), (e) => toast.error(e.message))} />
          ))}

          {showLoose && data.unread.length > 0 && (
            <section className="card !p-5" aria-labelledby="unread">
              <h3 id="unread" className="font-semibold">Not fully read</h3>
              <p className="mt-1 text-[13px] text-readable">Nothing, or only part, was pulled from these lines. An advisor should read them.</p>
              <ul className="mt-3 space-y-3 text-sm">{data.unread.map((l, i) => <li key={i} className="border-l-2 border-warning pl-3">{l}</li>)}</ul>
            </section>
          )}

          {showLoose && data.held.length > 0 && (
            <section className="card !p-5" aria-labelledby="held">
              <h3 id="held" className="font-semibold">Held back</h3>
              <ul className="mt-3 space-y-3 text-sm">
                {data.held.map((h, i) => {
                  const [kind, label] = setup.labels[h.key] ?? [undefined, h.key];
                  return (
                    <li key={i} className="border-l-2 border-warning pl-3">
                      <p className="font-medium">{label}{h.value !== true && `: ${show(kind, h.value)}`}</p>
                      <p>“{h.quote}”</p>
                      <p className="mt-1 text-[13px] text-readable">Why: {h.why}</p>
                    </li>
                  );
                })}
              </ul>
            </section>
          )}

          {shown.length === 0 && !(showLoose && advisor > 0) && <p className="text-sm text-readable">Nothing here.</p>}
        </div>
      </div>

      {data.email && (
        <section className="card mt-6" aria-labelledby="email">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <h3 id="email" className="font-semibold">Draft request to the carrier</h3>
              <p className="mt-1 text-[13px] text-readable">A draft only. Nothing is sent.</p>
            </div>
            <button className="btn-outline" onClick={() => navigator.clipboard.writeText(data.email).then(() => toast.success("Copied"), () => toast.error("Could not copy. Select the text instead."))}>
              <Copy className="size-4" aria-hidden /> Copy
            </button>
          </div>
          <pre className="mt-4 whitespace-pre-wrap break-words rounded-lg bg-muted p-4 font-[inherit] text-sm leading-6">{data.email}</pre>
        </section>
      )}
    </>
  );
}

type CardProps = { f: Finding; kind?: string; onShow?: () => void; onCorrect: (status: Status) => void };

function FindingCard({ f, kind, onShow, onCorrect }: CardProps) {
  const [label, style] = BADGE[f.status];
  return (
    <article className="card !p-5" aria-label={f.label}>
      <div className="flex items-start justify-between gap-3">
        <h3 className="font-semibold">{f.label}</h3>
        <span className={`shrink-0 rounded-full px-2.5 py-1 text-xs font-semibold ${style}`}>{label}</span>
      </div>
      {f.required !== true && (
        <p className="mt-2 text-sm">Contract asks for {show(kind, f.required)}. {f.have === null ? "Client: not on record." : `Client has ${show(kind, f.have)}.`}</p>
      )}
      <p className="mt-1 text-[13px] text-readable">{f.reason}</p>
      <div className="mt-4 flex flex-wrap items-center gap-2">
        {onShow && <button className="btn-outline" onClick={onShow}>Show in contract</button>}
        <Select label={`Correct this: ${f.label}`} placeholder="Correct this" className="!h-9 !rounded-full" value="" onChange={(v) => onCorrect(v as Status)}
          options={[{ value: "met", label: "Should be met" }, { value: "gap", label: "Should be a gap" }, { value: "advisor", label: "Should go to an advisor" }]} />
      </div>
    </article>
  );
}
