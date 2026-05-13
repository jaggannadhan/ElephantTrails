import { useTranslations } from "next-intl";

import type { UserRole } from "@/types/api";

interface RoleBadgeProps {
  role: UserRole;
  isVerifiedAgronomist?: boolean;
}

export function RoleBadge({ role, isVerifiedAgronomist }: RoleBadgeProps) {
  const t = useTranslations("roles");
  if (role === "ADMIN") {
    return (
      <span className="inline-flex items-center rounded-full bg-neutral-800 px-2 py-0.5 text-xs font-medium text-white">
        Admin
      </span>
    );
  }
  if (isVerifiedAgronomist) {
    return (
      <span className="inline-flex items-center rounded-full bg-primary px-2 py-0.5 text-xs font-medium text-white">
        Verified Agronomist
      </span>
    );
  }
  return (
    <span className="inline-flex items-center rounded-full bg-neutral-100 px-2 py-0.5 text-xs font-medium text-neutral-700">
      {t(role)}
    </span>
  );
}
