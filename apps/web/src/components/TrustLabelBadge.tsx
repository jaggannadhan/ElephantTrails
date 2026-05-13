import { useTranslations } from "next-intl";

import type { TrustLabel } from "@/types/api";

const STYLES: Record<TrustLabel, string> = {
  COMMUNITY_EXPERIENCE: "bg-neutral-100 text-neutral-700",
  EXPERT_INSIGHT: "bg-primary/10 text-primary",
  RESEARCH_BACKED: "bg-blue-50 text-blue-700",
  GOVERNMENT_SOURCE: "bg-amber-50 text-amber-700",
  NEEDS_LOCAL_VALIDATION: "bg-amber-100 text-amber-800",
  RISKY_UNVERIFIED_ADVICE: "bg-red-100 text-red-800",
};

export function TrustLabelBadge({ label }: { label: TrustLabel }) {
  const t = useTranslations("trustLabels");
  return (
    <span
      className={`inline-flex items-center rounded-full px-2 py-0.5 text-xs font-medium ${STYLES[label]}`}
    >
      {t(label)}
    </span>
  );
}
