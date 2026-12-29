import * as S from "@radix-ui/react-select";
import { Check, ChevronDown } from "lucide-react";

type Props = {
  label: string;
  value: string;
  onChange: (value: string) => void;
  options: { value: string; label: string }[];
  placeholder?: string;
  className?: string;
  disabled?: boolean;
};

export function Select({ label, value, onChange, options, placeholder, className = "", disabled }: Props) {
  return (
    <S.Root value={value} onValueChange={onChange} disabled={disabled}>
      <S.Trigger
        aria-label={label}
        className={`inline-flex h-10 items-center justify-between gap-2 rounded-lg border border-input bg-white px-3 text-left text-[13px] font-medium disabled:opacity-50 ${className}`}
      >
        <span className="truncate"><S.Value placeholder={placeholder} /></span>
        <S.Icon><ChevronDown className="size-4 shrink-0 text-readable" /></S.Icon>
      </S.Trigger>
      <S.Portal>
        <S.Content position="popper" sideOffset={4} className="z-50 min-w-[var(--radix-select-trigger-width)] rounded-lg border bg-white p-1 shadow-md">
          <S.Viewport>
            {options.map((o) => (
              <S.Item key={o.value} value={o.value} className="flex cursor-default items-center justify-between gap-4 rounded-md px-3 py-2 text-[13px] outline-none data-[highlighted]:bg-accent">
                <S.ItemText>{o.label}</S.ItemText>
                <S.ItemIndicator><Check className="size-4" /></S.ItemIndicator>
              </S.Item>
            ))}
          </S.Viewport>
        </S.Content>
      </S.Portal>
    </S.Root>
  );
}
