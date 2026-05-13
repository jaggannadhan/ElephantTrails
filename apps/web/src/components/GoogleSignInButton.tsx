"use client";

import { GoogleLogin } from "@react-oauth/google";
import { useLocale, useTranslations } from "next-intl";
import { useState } from "react";

import { useRouter } from "@/i18n/navigation";
import { ApiError } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

const GOOGLE_CLIENT_ID = process.env.NEXT_PUBLIC_GOOGLE_CLIENT_ID ?? "";

export function GoogleSignInButton() {
  const t = useTranslations("auth");
  const tErrors = useTranslations("errors");
  const { loginWithGoogle } = useAuth();
  const router = useRouter();
  const locale = useLocale();
  const [error, setError] = useState<string | null>(null);

  if (!GOOGLE_CLIENT_ID) {
    return (
      <div className="rounded-md border border-dashed border-neutral-300 px-3 py-2 text-xs text-neutral-500">
        {t("googleNotConfigured")}
      </div>
    );
  }

  return (
    <div className="space-y-2">
      <div className="flex justify-center">
        <GoogleLogin
          onSuccess={async (response) => {
            setError(null);
            const credential = response.credential;
            if (!credential) {
              setError(t("errorGoogleGeneric"));
              return;
            }
            try {
              const lang = locale === "ta" ? "ta" : "en";
              const user = await loginWithGoogle(credential, lang);
              router.replace(user.profile?.district ? "/home" : "/onboarding");
            } catch (err) {
              if (err instanceof ApiError) {
                setError(err.message || t("errorGoogleGeneric"));
              } else if (err instanceof TypeError) {
                setError(tErrors("network"));
              } else {
                setError(t("errorGoogleGeneric"));
              }
            }
          }}
          onError={() => setError(t("errorGoogleGeneric"))}
          locale={locale === "ta" ? "ta" : "en"}
          theme="outline"
          size="large"
          width="320"
        />
      </div>
      {error && (
        <div className="rounded-md bg-red-50 px-3 py-2 text-sm text-red-700">
          {error}
        </div>
      )}
    </div>
  );
}
