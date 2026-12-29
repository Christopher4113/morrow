import { FileText, ScrollText, ShieldCheck } from "lucide-react";
import { useCallback, useEffect, useState } from "react";
import { NavLink, Outlet, useLocation, useNavigate, useOutletContext } from "react-router-dom";
import { getSetup, type Setup } from "../lib/api";
import Brand from "./Brand";
import { Select } from "./ui/select";

const NAV = [
  { to: "/policies", label: "Policies", icon: ShieldCheck },
  { to: "/applications", label: "Applications", icon: FileText },
  { to: "/contracts", label: "Contracts", icon: ScrollText },
];

type Ctx = { setup: Setup; client: string; setClient: (id: string) => void };
export const usePortal = () => useOutletContext<Ctx>();

export default function PortalLayout() {
  const [setup, setSetup] = useState<Setup>();
  const [client, setClient] = useState("");
  const [error, setError] = useState("");
  const { pathname } = useLocation();
  const navigate = useNavigate();

  const load = useCallback(() => {
    setError("");
    getSetup().then((s) => { setSetup(s); setClient(Object.keys(s.policies)[0]); }, (e) => setError(e.message));
  }, []);
  useEffect(load, [load]);

  const picker = setup && (
    <Select
      label="Client" className="w-full" value={client} onChange={setClient}
      options={Object.entries(setup.policies).map(([value, p]) => ({ value, label: p.name }))}
    />
  );

  return (
    <div className="min-h-screen">
      <header className="flex h-[68px] items-center border-b border-border/50 bg-white px-5 md:px-7"><Brand /></header>
      <div className="flex flex-col md:flex-row">
        <aside className="hidden w-64 shrink-0 border-r border-border/50 px-3.5 py-6 md:block md:min-h-[calc(100vh-68px)]">
          <div className="mb-6">{picker}</div>
          <nav aria-label="Main" className="space-y-1">
            {NAV.map(({ to, label, icon: Icon }) => (
              <NavLink
                key={to} to={to}
                className={({ isActive }) => `flex h-11 items-center gap-3 rounded-lg px-3 text-sm font-semibold ${isActive ? "bg-primary-wash text-primary" : "text-muted-foreground hover:text-foreground"}`}
              >
                <Icon className="size-4" aria-hidden />{label}
              </NavLink>
            ))}
          </nav>
        </aside>
        <div className="grid grid-cols-2 gap-3 border-b px-5 py-3 md:hidden">
          <Select label="Page" className="w-full" value={pathname} onChange={(to) => navigate(to)} options={NAV.map((n) => ({ value: n.to, label: n.label }))} />
          {picker}
        </div>
        <main className="min-w-0 flex-1 px-5 pb-16 pt-8 md:px-7">
          <div className="mx-auto max-w-[1000px]">
            {error && (
              <div role="alert" className="card">
                <p className="text-sm">{error}</p>
                <button className="btn-outline mt-4" onClick={load}>Try again</button>
              </div>
            )}
            {!error && !setup && <p role="status" className="text-sm text-readable">Loading</p>}
            {setup && <Outlet context={{ setup, client, setClient } satisfies Ctx} />}
          </div>
        </main>
      </div>
    </div>
  );
}
