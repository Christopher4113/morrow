export type Status = "met" | "gap" | "advisor";
export type Value = number | string | boolean | null;
export type Reader = "llm" | "rules";

export type Policy = { name: string; trade: string } & Record<string, Record<string, Value> | string | undefined>;
export type Sample = { id: string; title: string; policy: string; text: string };
export type Setup = {
  policies: Record<string, Policy>;
  labels: Record<string, [kind: string, label: string]>;
  samples: Sample[];
};
export type Finding = { key: string; label: string; required: Value; have: Value; status: Status; reason: string; quote: string };
export type Review = {
  findings: Finding[];
  unread: string[];
  held: { key: string; value: Value; quote: string; why: string }[];
  counts: Record<Status, number>;
  clear: boolean;
  email: string;
};

async function call<T>(path: string, init?: RequestInit): Promise<T> {
  let body: any;
  let res: Response;
  try {
    res = await fetch(`/api${path}`, init);
    body = await res.json();
  } catch {
    throw new Error("Could not reach the server. Check that the backend is running.");
  }
  if (res.status === 422) throw new Error("The contract text is too short or too long.");
  if (!res.ok) throw new Error(typeof body.detail === "string" ? body.detail : "Something went wrong. Try again.");
  return body;
}

const post = <T,>(path: string, body: object) =>
  call<T>(path, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });

export const getSetup = () => call<Setup>("/setup");
export const review = (contract: string, policy: string, extractor: Reader) => post<Review>("/review", { contract, policy, extractor });
export const correct = (contract: string, policy: string, key: string, status: Status) =>
  post<{ saved: boolean }>("/correct", { contract, policy, key, status });
export function readPdf(file: File) {
  const body = new FormData();
  body.append("file", file);
  return call<{ text: string }>("/pdf", { method: "POST", body });
}

export function show(kind: string | undefined, value: Value | undefined) {
  if (value === null || value === undefined) return "not on record";
  if (typeof value === "boolean") return value ? "Yes" : "No";
  if (kind === "limit" && typeof value === "number") return `$${value.toLocaleString("en-US")}`;
  return kind === "days" ? `${value} days` : String(value);
}
