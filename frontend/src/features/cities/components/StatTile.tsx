import type { LucideIcon } from "lucide-react";

type StatTileProps = {
  icon: LucideIcon;
  label: string;
  value: string;
  hint?: string;
};

export function StatTile({ icon: Icon, label, value, hint }: StatTileProps) {
  return (
    <div className="rounded-lg border border-gray-200 bg-gray-50 p-3">
      <dt className="mb-1 flex items-center gap-2 text-sm font-medium text-gray-700">
        <Icon className="w-4 min-w-4" aria-hidden="true" />
        {label}
      </dt>
      <dd className="text-lg font-semibold text-gray-900">{value}</dd>
      {hint && <dd className="text-xs text-gray-500">{hint}</dd>}
    </div>
  );
}
