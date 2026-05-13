"use client";

import { useLocale, useTranslations } from "next-intl";

import { usePathname, useRouter } from "@/i18n/navigation";
import { routing } from "@/i18n/routing";

export function LanguageSwitcher() {
  const t = useTranslations("languages");
  const locale = useLocale();
  const router = useRouter();
  const pathname = usePathname();

  return (
    <div className="inline-flex rounded-md border border-neutral-200 bg-white text-xs">
      {routing.locales.map((loc) => (
        <button
          key={loc}
          type="button"
          onClick={() => router.replace(pathname, { locale: loc })}
          className={`px-3 py-1.5 transition first:rounded-l-md last:rounded-r-md ${
            loc === locale
              ? "bg-primary text-white"
              : "text-neutral-600 hover:bg-neutral-50"
          }`}
        >
          {t(loc)}
        </button>
      ))}
    </div>
  );
}
