import {
  Briefcase, Building2, Car, Check, ChevronLeft, Cpu, FileSignature, FileUp, Gavel, HardHat, Landmark, Lock, Megaphone,
  Package, ShieldCheck, ShieldHalf, Umbrella, Users, Wine, Wrench, type LucideIcon,
} from "lucide-react";
import { useEffect, useState, type Dispatch, type FormEvent, type SetStateAction } from "react";
import { Link, Navigate, Outlet, useLocation, useNavigate, useOutletContext } from "react-router-dom";
import { toast } from "sonner";
import Brand from "../components/Brand";
import { addressErrors, isDone, load, missingBefore, save, STEPS, type Addr, type Form } from "../lib/draft";
import { useSession } from "../lib/session";

const BLOCKED: Record<number, string> = { 0: "Choose at least one coverage first.", 2: "Finish your business address first." };

type Ctx = { form: Form; setForm: Dispatch<SetStateAction<Form>>; goTo: (i: number) => void; blocked: boolean };
const useApply = () => useOutletContext<Ctx>();

export default function Apply() {
  const { signedIn } = useSession();
  const [form, setForm] = useState(load);
  const { pathname, state, key } = useLocation();
  const navigate = useNavigate();
  const current = STEPS.findIndex((s) => s.path === pathname.replace(/\/+$/, ""));
  const missing = missingBefore(form, current);
  const blocked = !!state?.blocked && missingBefore(form, current + 1) === current;

  useEffect(() => save(form), [form]);

  // After each move, focus what is missing, or the new page's heading.
  useEffect(() => {
    const target = state?.blocked && document.querySelector<HTMLElement>('main [aria-invalid="true"], main [name="products"]');
    if (target) target.focus();
    else if (key !== "default") document.querySelector<HTMLElement>("main h1")?.focus();
  }, [key]);

  /** Opens step i, or the earlier step that blocks it with a message saying why. */
  function goTo(i: number) {
    const m = missingBefore(form, i);
    if (m === -1) navigate(STEPS[i].path);
    else navigate(STEPS[m].path, { state: { blocked: true }, replace: m === current });
  }

  if (missing !== -1) return <Navigate to={STEPS[missing].path} state={{ blocked: true }} replace />;

  const steps = (
    <ol>
      {STEPS.map((s, i) => {
        const locked = missingBefore(form, i) !== -1;
        const done = isDone(form, i) && i !== current;
        const marker = done ? "border-2 border-[var(--green)] bg-[var(--green)] text-white" : i === current ? "border-2 border-[var(--green)] bg-white" : "border-2 border-dashed border-[var(--line)] bg-white";
        const body = (
          <>
            <span className={`relative z-10 grid size-5 shrink-0 place-items-center rounded-full ${marker}`}>{done && <Check className="size-3" strokeWidth={3} aria-hidden />}</span>
            {s.name}
            {done && <span className="sr-only">, finished</span>}
            {locked && <><Lock className="size-3.5" aria-hidden /><span className="sr-only">, locked</span></>}
          </>
        );
        const row = "flex items-center gap-3 rounded text-left text-sm";
        return (
          <li key={s.path} className="relative pb-7 last:pb-0">
            {i < STEPS.length - 1 && <span className="absolute left-[9.5px] top-5 h-full w-px bg-[var(--line)]" aria-hidden />}
            {locked ? (
              <button type="button" aria-disabled="true" onClick={() => goTo(i)} className={`${row} cursor-default text-[var(--muted-ink)]`}>{body}</button>
            ) : (
              <Link to={s.path} aria-current={i === current ? "step" : undefined} className={`${row} hover:underline ${i === current ? "font-semibold" : ""}`}>{body}</Link>
            )}
          </li>
        );
      })}
    </ol>
  );

  return (
    <div className="apply min-h-screen bg-white">
      <header className="flex min-h-[72px] flex-wrap items-center justify-between gap-x-4 gap-y-2 border-b border-[var(--line)] px-5 py-3.5 lg:px-8">
        <Brand />
        <div className="flex items-center gap-4 text-sm font-medium">
          {signedIn && <Link to="/applications" className="inline-flex items-center gap-1 hover:underline"><ChevronLeft className="size-4" aria-hidden />Back to portal</Link>}
          <button type="button" className="rounded-lg bg-[var(--wash)] px-3.5 py-2.5" onClick={() => toast("This is an unofficial prototype, so there is no support team behind it.")}>Need help?</button>
        </div>
      </header>
      <div className="flex flex-col lg:flex-row">
        <nav aria-label="Application steps" className="hidden w-[280px] shrink-0 border-r border-[var(--line)] px-8 py-10 lg:block lg:min-h-[calc(100vh-72px)]">{steps}</nav>
        <details key={key} className="border-b border-[var(--line)] px-5 py-4 lg:hidden">
          <summary className="cursor-pointer text-sm font-semibold">Step {current + 1} of {STEPS.length}: {STEPS[current].name}</summary>
          <nav aria-label="Application steps" className="pt-5">{steps}</nav>
        </details>
        <main className="min-w-0 flex-1 px-5 py-10 lg:px-8">
          <div className="mx-auto max-w-[640px]">
            <div role="status">
              {blocked && <p className="mb-6 rounded-xl border border-[var(--error)] px-4 py-3 text-sm font-medium text-[var(--error)]">{BLOCKED[current]}</p>}
            </div>
            <Outlet context={{ form, setForm, goTo, blocked } satisfies Ctx} />
          </div>
        </main>
      </div>
    </div>
  );
}

function Heading({ children, note }: { children: string; note: string }) {
  return (
    <>
      <h1 tabIndex={-1} className="text-[32px] font-medium leading-tight tracking-[-.03em]">{children}</h1>
      <p className="mt-2 text-[var(--muted-ink)]">{note}</p>
    </>
  );
}

function Buttons({ back, next }: { back?: number; next?: () => void }) {
  const { goTo } = useApply();
  return (
    <div className="mt-10 flex justify-between gap-3">
      {back !== undefined ? <button type="button" className="apply-btn !bg-[#1b1b1b]" onClick={() => goTo(back)}>Back</button> : <span />}
      {next && <button type="button" className="apply-btn" onClick={next}>Continue</button>}
    </div>
  );
}

const PRODUCTS: [name: string, caption: string, icon: LucideIcon][] = [
  ["D&O", "Claims against directors and officers", Gavel],
  ["Tech E&O", "Mistakes in technology work", Cpu],
  ["Misc E&O", "Mistakes in professional work", Briefcase],
  ["Cyber", "Breaches and ransomware", ShieldCheck],
  ["EPL", "Claims from employees", Users],
  ["Fiduciary", "Managing benefit plans", Landmark],
  ["Media", "Content and advertising claims", Megaphone],
  ["Umbrella", "Extra limits over other policies", Umbrella],
  ["Workers' Comp", "Injuries at work", HardHat],
  ["Property", "Buildings and contents", Building2],
  ["GL", "Injury and damage to others", ShieldHalf],
  ["BOP", "Property and liability together", Package],
  ["Commercial Auto", "Vehicles used for work", Car],
  ["Liquor Liability", "Serving or selling alcohol", Wine],
  ["Surety Bonds", "Guarantees that work gets done", FileSignature],
  ["Tools & Equipment", "Gear that moves between sites", Wrench],
];

export function Products() {
  const { form, setForm, goTo } = useApply();
  const toggle = (name: string) =>
    setForm((f) => ({ ...f, products: f.products.includes(name) ? f.products.filter((p) => p !== name) : [...f.products, name] }));
  return (
    <>
      <Heading note="Pick every coverage you want quoted.">Choose products</Heading>
      <div role="group" aria-label="Coverages" className="mt-8 grid grid-cols-1 gap-3 sm:grid-cols-2">
        {PRODUCTS.map(([name, caption, Icon]) => (
          <label key={name} className="flex cursor-pointer items-center gap-3 rounded-xl border border-[var(--line)] p-4 has-[:checked]:border-[var(--green)]">
            <Icon className="size-5 shrink-0" aria-hidden />
            <span className="min-w-0 flex-1">{name}<span className="block text-xs text-[var(--muted-ink)]">{caption}</span></span>
            <input type="checkbox" name="products" aria-label={name} checked={form.products.includes(name)} onChange={() => toggle(name)} className="size-[22px] shrink-0 accent-[var(--green)]" />
          </label>
        ))}
      </div>
      <Buttons next={() => goTo(1)} />
    </>
  );
}

export function Documents() {
  const { form, setForm, goTo } = useApply();
  const add = (files: FileList | null) => {
    const names = Array.from(files ?? [], (f) => f.name);
    setForm((f) => ({ ...f, documents: [...new Set([...f.documents, ...names])] }));
  };
  return (
    <>
      <Heading note="Optional. Add current policies or past applications.">Existing documents</Heading>
      <label
        className="mt-8 flex cursor-pointer flex-col items-center gap-2 rounded-xl border border-dashed border-[var(--input-border)] bg-[var(--wash)] px-4 py-10 text-center has-[:focus-visible]:outline has-[:focus-visible]:outline-2 has-[:focus-visible]:outline-[var(--green)]"
        onDragOver={(e) => e.preventDefault()} onDrop={(e) => { e.preventDefault(); add(e.dataTransfer.files); }}
      >
        <FileUp className="size-6" aria-hidden />
        <span className="font-medium">Drop files or browse</span>
        <span className="text-xs text-[var(--muted-ink)]">Only file names are listed. Nothing is uploaded.</span>
        <input type="file" multiple className="sr-only" onChange={(e) => { add(e.target.files); e.target.value = ""; }} />
      </label>
      {form.documents.length > 0 && <ul aria-label="Chosen files" className="mt-4 divide-y divide-[var(--line)] text-sm">{form.documents.map((n) => <li key={n} className="break-all py-2.5">{n}</li>)}</ul>}
      <Buttons back={0} next={() => { setForm((f) => ({ ...f, documentsSeen: true })); goTo(2); }} />
    </>
  );
}

const FIELDS: [field: keyof Addr, label: string, autoComplete: string, className: string][] = [
  ["street", "Street address", "address-line1", "sm:col-span-6"],
  ["suite", "Suite or unit (optional)", "address-line2", "sm:col-span-6"],
  ["city", "City", "address-level2", "sm:col-span-3"],
  ["state", "State", "address-level1", "sm:col-span-1"],
  ["zip", "ZIP code", "postal-code", "sm:col-span-2"],
];

function AddressBlock({ id, legend, showErrors }: { id: "primary" | "mailing"; legend: string; showErrors: boolean }) {
  const { form, setForm } = useApply();
  const errors = showErrors ? addressErrors(form[id]) : {};
  return (
    <fieldset className="mt-8">
      <legend className="text-xl font-medium">{legend}</legend>
      <div className="mt-4 grid gap-4 sm:grid-cols-6">
        {FIELDS.map(([field, label, auto, className]) => {
          const name = `${id}.${field}`;
          return (
            <div key={name} className={className}>
              <label htmlFor={name} className="text-base">{label}</label>
              <input
                id={name} name={name} className="apply-input" autoComplete={`section-${id} ${auto}`} value={form[id][field]}
                required={field !== "suite"} aria-invalid={!!errors[field]} aria-describedby={errors[field] && `${name}-error`}
                onChange={(e) => { const value = e.target.value; setForm((f) => ({ ...f, [id]: { ...f[id], [field]: value } })); }}
              />
              {errors[field] && <p id={`${name}-error`} className="mt-1.5 text-sm text-[var(--error)]">{errors[field]}</p>}
            </div>
          );
        })}
      </div>
    </fieldset>
  );
}

export function Address() {
  const { form, setForm, goTo, blocked } = useApply();
  const submit = (e: FormEvent) => { e.preventDefault(); goTo(3); };
  return (
    <form noValidate onSubmit={submit}>
      <Heading note="Where your business operates.">Business address</Heading>
      <AddressBlock id="primary" legend="Primary business address" showErrors={blocked} />
      <label className="mt-6 flex cursor-pointer items-center gap-3">
        <input type="checkbox" name="mailingDiffers" className="size-[22px] accent-[var(--green)]" checked={form.mailingDiffers} onChange={(e) => { const mailingDiffers = e.target.checked; setForm((f) => ({ ...f, mailingDiffers })); }} />
        My mailing address is different
      </label>
      {form.mailingDiffers && <AddressBlock id="mailing" legend="Mailing address" showErrors={blocked} />}
      <div className="mt-10 flex justify-between gap-3">
        <button type="button" className="apply-btn !bg-[#1b1b1b]" onClick={() => goTo(1)}>Back</button>
        <button className="apply-btn">Continue</button>
      </div>
    </form>
  );
}

export function Placeholder({ title }: { title: string }) {
  const { goTo } = useApply();
  const organization = title === "Organization";
  return (
    <>
      <Heading note="Not part of this prototype">{title}</Heading>
      <Buttons back={organization ? 2 : 3} next={organization ? () => goTo(4) : undefined} />
    </>
  );
}
