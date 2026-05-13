"use client";

import { useTranslations } from "next-intl";
import { useEffect } from "react";

import { useRouter } from "@/i18n/navigation";
import { useAuth } from "@/lib/auth-context";

export function AuthGate({ children }: { children: React.ReactNode }) {
  const { hydrated, hasToken, user, isLoading } = useAuth();
  const router = useRouter();
  const t = useTranslations("common");

  useEffect(() => {
    if (hydrated && !hasToken) {
      router.replace("/login");
    }
  }, [hydrated, hasToken, router]);

  if (!hydrated || isLoading) {
    return (
      <div className="py-16 text-center text-sm text-neutral-500">
        {t("loading")}
      </div>
    );
  }
  if (!hasToken || !user) {
    return null;
  }
  return <>{children}</>;
}
