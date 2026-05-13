import { setRequestLocale } from "next-intl/server";
import { getTranslations } from "next-intl/server";

import { AppShell } from "@/components/AppShell";
import { Link } from "@/i18n/navigation";

export default async function LandingPage({
  params,
}: {
  params: Promise<{ locale: string }>;
}) {
  const { locale } = await params;
  setRequestLocale(locale);
  const tApp = await getTranslations("app");
  const tLanding = await getTranslations("landing");

  return (
    <AppShell>
      <section className="py-12 text-center">
        <h1 className="text-5xl font-bold tracking-tight text-primary">
          {tApp("name")}
        </h1>
        <p className="mt-2 text-2xl text-earth">{tApp("nameTamil")}</p>
        <p className="mx-auto mt-8 max-w-2xl text-lg text-neutral-700">
          {tApp("tagline")}
        </p>
        <p className="mx-auto mt-2 max-w-2xl text-sm text-neutral-500">
          {tApp("subtagline")}
        </p>
        <div className="mt-10 flex justify-center gap-3">
          <Link
            href="/register"
            className="rounded-md bg-primary px-6 py-2.5 text-sm font-medium text-white hover:bg-primary/90"
          >
            {tLanding("ctaPrimary")}
          </Link>
          <Link
            href="/login"
            className="rounded-md border border-primary px-6 py-2.5 text-sm font-medium text-primary hover:bg-primary/5"
          >
            {tLanding("ctaSecondary")}
          </Link>
        </div>
      </section>

      <section className="grid gap-6 py-12 md:grid-cols-3">
        {[1, 2, 3].map((n) => (
          <article
            key={n}
            className="rounded-lg border border-neutral-200 bg-white p-6"
          >
            <h2 className="text-lg font-semibold text-neutral-900">
              {tLanding(`valueProp${n}Title` as "valueProp1Title")}
            </h2>
            <p className="mt-2 text-sm leading-relaxed text-neutral-700">
              {tLanding(`valueProp${n}Body` as "valueProp1Body")}
            </p>
          </article>
        ))}
      </section>
    </AppShell>
  );
}
