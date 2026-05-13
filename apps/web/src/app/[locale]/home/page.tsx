"use client";

import { useTranslations } from "next-intl";

import { AppShell } from "@/components/AppShell";
import { AuthGate } from "@/components/AuthGate";
import { Link } from "@/i18n/navigation";
import { useAuth } from "@/lib/auth-context";

function HomeContent() {
  const tHome = useTranslations("home");
  const { user } = useAuth();
  if (!user) return null;

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-semibold text-neutral-900">
        {tHome("welcome", { name: user.name })}
      </h1>
      {user.profile?.district ? (
        <p className="rounded-md bg-primary/5 px-4 py-3 text-sm text-primary">
          {tHome("profileComplete", { district: user.profile.district })}
        </p>
      ) : (
        <Link
          href="/onboarding"
          className="inline-flex rounded-md bg-primary px-4 py-2 text-sm font-medium text-white hover:bg-primary/90"
        >
          {tHome("completeProfile")}
        </Link>
      )}
      <div className="rounded-lg border border-dashed border-neutral-300 bg-white p-8 text-center text-sm text-neutral-500">
        {tHome("phasePlaceholder")}
      </div>
    </div>
  );
}

export default function HomePage() {
  return (
    <AppShell>
      <AuthGate>
        <HomeContent />
      </AuthGate>
    </AppShell>
  );
}
