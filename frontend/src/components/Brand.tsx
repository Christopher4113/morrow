/** Shown on every page. This is not the company's product and must say so. */
export default function Brand() {
  return (
    <div className="flex items-center gap-3">
      <span className="text-[17px] font-semibold tracking-tight">Contract check</span>
      <span className="rounded-full border px-2.5 py-1 text-[11px] font-medium text-readable">Unofficial prototype</span>
    </div>
  );
}
