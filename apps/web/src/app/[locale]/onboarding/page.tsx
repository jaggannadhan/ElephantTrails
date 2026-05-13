import { setRequestLocale } from "next-intl/server";
import { getTranslations } from "next-intl/server";

import { AppShell } from "@/components/AppShell";
import { AuthGate } from "@/components/AuthGate";
import { OnboardingForm } from "@/features/auth/onboarding-form";

export default async function OnboardingPage({
  params,
}: {
  params: Promise<{ locale: string }>;
}) {
  const { locale } = await params;
  setRequestLocale(locale);
  const t = await getTranslations("onboarding");

  return (
    <AppShell>
      <AuthGate>
        <div className="mx-auto max-w-2xl py-6">
          <h1 className="text-2xl font-semibold text-neutral-900">
            {t("title")}
          </h1>
          <p className="mt-1 text-sm text-neutral-600">{t("subtitle")}</p>
          <div className="mt-8 rounded-lg border border-neutral-200 bg-white p-6">
            <OnboardingForm />
          </div>
        </div>
      </AuthGate>
    </AppShell>
  );
}
