import { ArrowRight, FilePenLine } from "lucide-react";
import { Link } from "react-router-dom";

export default function Applications() {
  return (
    <>
      <p className="eyebrow">In progress</p>
      <h1 className="page-title">Your <b>applications.</b></h1>
      <section aria-labelledby="continue" className="mt-8 flex flex-col gap-4 rounded-lg border border-[#E0B84C] bg-[#FFF6DB] p-5 sm:flex-row sm:items-center">
        <span className="grid size-11 shrink-0 place-items-center rounded-lg bg-white/70"><FilePenLine className="size-5" aria-hidden /></span>
        <div className="flex-1">
          <h2 id="continue" className="font-semibold">Continue your application</h2>
          <p className="mt-0.5 text-[13px] text-readable">Needs your input: coverages and business address</p>
        </div>
        <Link to="/apply" className="btn">Continue <ArrowRight className="size-4" aria-hidden /></Link>
      </section>
    </>
  );
}
