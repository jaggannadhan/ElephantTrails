import { setRequestLocale } from "next-intl/server";
import { getTranslations } from "next-intl/server";

import { AppShell } from "@/components/AppShell";
import { GoogleSignInButton } from "@/components/GoogleSignInButton";
import { LoginForm } from "@/features/auth/login-form";
import { Link } from "@/i18n/navigation";

export default async function LoginPage({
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
          {tAuth("loginTitle")}
        </h1>
        <p className="mt-1 text-sm text-neutral-600">
          {tAuth("loginSubtitle")}
        </p>
        <div className="mt-8 rounded-lg border border-neutral-200 bg-white p-6 space-y-6">
          <GoogleSignInButton />
          <div className="flex items-center gap-3 text-xs uppercase tracking-wide text-neutral-400">
            <span className="h-px flex-1 bg-neutral-200" />
            <span>{tAuth("orDivider")}</span>
            <span className="h-px flex-1 bg-neutral-200" />
          </div>
          <LoginForm />
        </div>
        <p className="mt-4 text-center text-sm text-neutral-600">
          {tAuth("noAccount")}{" "}
          <Link
            href="/register"
            className="font-medium text-primary hover:underline"
          >
            {tAuth("submitRegister")}
          </Link>
        </p>
      </div>
    </AppShell>
  );
}
