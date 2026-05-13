import { setRequestLocale } from "next-intl/server";
import { getTranslations } from "next-intl/server";

import { AppShell } from "@/components/AppShell";
import { GoogleSignInButton } from "@/components/GoogleSignInButton";
import { RegisterForm } from "@/features/auth/register-form";
import { Link } from "@/i18n/navigation";

export default async function RegisterPage({
  params,
}: {
  params: Promise<{ locale: string }>;
}) {
  const { locale } = await params;
  setRequestLocale(locale);
  const tAuth = await getTranslations("auth");

  return (
    <AppShell>
      <div className="mx-auto max-w-md py-8">
        <h1 className="text-2xl font-semibold text-neutral-900">
          {tAuth("registerTitle")}
        </h1>
        <p className="mt-1 text-sm text-neutral-600">
          {tAuth("registerSubtitle")}
        </p>
        <div className="mt-8 rounded-lg border border-neutral-200 bg-white p-6 space-y-6">
          <GoogleSignInButton />
          <div className="flex items-center gap-3 text-xs uppercase tracking-wide text-neutral-400">
            <span className="h-px flex-1 bg-neutral-200" />
            <span>{tAuth("orDivider")}</span>
            <span className="h-px flex-1 bg-neutral-200" />
          </div>
          <RegisterForm />
        </div>
        <p className="mt-4 text-center text-sm text-neutral-600">
          {tAuth("haveAccount")}{" "}
          <Link
            href="/login"
            className="font-medium text-primary hover:underline"
          >
            {tAuth("submitLogin")}
          </Link>
        </p>
      </div>
    </AppShell>
  );
}
