import Stats from "../components/Stats";
import { usePortal } from "../components/PortalLayout";
import { show, type Value } from "../lib/api";

const LINES: Record<string, string> = {
  gl: "General liability",
  auto: "Commercial auto",
  wc: "Workers' compensation",
  umbrella: "Umbrella/excess",
  professional: "Professional liability",
  cyber: "Cyber liability",
};
const NAMES: Record<string, string> = { ...LINES, general: "Notice and insurer rating" };

export default function Policies() {
  const { setup, client } = usePortal();
  const policy = setup.policies[client];
  const cover = (line: string) => policy[line] as Record<string, Value> | undefined;
  const carried = Object.keys(LINES).filter(cover);
  const absent = Object.keys(LINES).filter((l) => !cover(l));
  const unknown = Object.keys(setup.labels).filter((k) => {
    const [line, field] = k.split(".");
    return cover(line) && cover(line)![field] == null;
  });

  return (
    <>
      <p className="eyebrow">{policy.trade}</p>
      <h1 className="page-title">Your <b>policies.</b></h1>
      <p className="mt-3 text-sm text-readable">{policy.name}</p>
      <Stats items={[
        { label: "Coverages", value: carried.length, caption: "Carried today" },
        { label: "General liability", value: show("limit", cover("gl")?.each_occurrence), caption: "Each occurrence" },
        { label: "Not on record", value: unknown.length, caption: "To check on the policy" },
      ]} />
      <div className="mt-8 grid items-start gap-6 xl:grid-cols-2">
        {[...carried, "general"].map((line) => (
          <section key={line} className="card" aria-labelledby={line}>
            <h2 id={line} className="text-[19px] font-bold">{NAMES[line]}</h2>
            <dl className="mt-4 divide-y text-sm">
              {Object.entries(setup.labels).filter(([k]) => k.startsWith(`${line}.`)).map(([k, [kind, label]]) => {
                const value = cover(line)?.[k.split(".")[1]];
                const short = label.replace(`${NAMES[line]}, `, "");
                return (
                  <div key={k} className="flex justify-between gap-4 py-2.5">
                    <dt className="text-readable">{short[0].toUpperCase() + short.slice(1)}</dt>
                    <dd className="shrink-0 font-semibold">{value == null ? "Not on record" : show(kind, value)}</dd>
                  </div>
                );
              })}
            </dl>
          </section>
        ))}
      </div>
      {absent.length > 0 && <p className="mt-6 text-sm text-readable">Not carried: {absent.map((l) => LINES[l]).join(", ")}.</p>}
    </>
  );
}
