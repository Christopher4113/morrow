export default function Stats({ items }: { items: { label: string; value: string | number; caption: string }[] }) {
  return (
    <dl className="mt-8 grid grid-cols-3 divide-x border-y py-6">
      {items.map((s) => (
        <div key={s.label} className="px-3 first:pl-0 sm:px-6">
          <dt className="text-xs font-medium text-readable">{s.label}</dt>
          <dd className="mt-1 text-lg font-bold sm:text-2xl">{s.value}</dd>
          <dd className="mt-1 text-xs text-readable">{s.caption}</dd>
        </div>
      ))}
    </dl>
  );
}
