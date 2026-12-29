export type Addr = { street: string; suite: string; city: string; state: string; zip: string };
export type Form = {
  products: string[];
  documents: string[];
  documentsSeen: boolean;
  primary: Addr;
  mailingDiffers: boolean;
  mailing: Addr;
};

const emptyAddr: Addr = { street: "", suite: "", city: "", state: "", zip: "" };
const empty: Form = { products: [], documents: [], documentsSeen: false, primary: emptyAddr, mailingDiffers: false, mailing: emptyAddr };

/** What the application would send. The mailing address is left out unless the box is ticked. */
export function toDraft(f: Form) {
  return {
    products: f.products,
    documents: f.documents,
    primary: f.primary,
    ...(f.mailingDiffers && { mailing: f.mailing }),
  };
}

export function load(): Form {
  try {
    return { ...empty, ...JSON.parse(sessionStorage.getItem("apply.form") ?? "{}") };
  } catch {
    return empty;
  }
}

export function save(f: Form) {
  try {
    sessionStorage.setItem("apply.form", JSON.stringify(f)); // keeps hidden mailing values
    sessionStorage.setItem("apply.draft", JSON.stringify(toDraft(f)));
  } catch {
    // Storage can be blocked or full. The draft still lives in memory.
  }
}

export function addressErrors(a: Addr) {
  const e: Partial<Record<keyof Addr, string>> = {};
  if (!a.street.trim()) e.street = "Enter a street address.";
  if (!a.city.trim()) e.city = "Enter a city.";
  if (!/^[a-z]{2}$/i.test(a.state.trim())) e.state = "Enter a two-letter state, such as TX.";
  if (!/^\d{5}(-\d{4})?$/.test(a.zip.trim())) e.zip = "Enter a 5-digit ZIP code.";
  return e;
}

const ok = (a: Addr) => Object.keys(addressErrors(a)).length === 0;

export const STEPS = [
  { path: "/apply", name: "Choose products" },
  { path: "/apply/documents", name: "Existing documents" },
  { path: "/apply/address", name: "Business address" },
  { path: "/apply/organization", name: "Organization" },
  { path: "/apply/review", name: "Review" },
];

/** Index of the first required step before `target` that is not finished, or -1. Documents are optional. */
export function missingBefore(f: Form, target: number) {
  if (target > 0 && f.products.length === 0) return 0;
  if (target > 2 && !(ok(f.primary) && (!f.mailingDiffers || ok(f.mailing)))) return 2;
  return -1;
}

export const isDone = (f: Form, i: number) =>
  i === 1 ? f.documentsSeen : (i === 0 || i === 2) && missingBefore(f, i + 1) === -1;
