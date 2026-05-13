"use client";

import { useTranslations } from "next-intl";

import { Link, useRouter } from "@/i18n/navigation";
import { useAuth } from "@/lib/auth-context";

import { LanguageSwitcher } from "./LanguageSwitcher";
import { Button } from "./Field";
import { RoleBadge } from "./RoleBadge";

export function Navbar() {
  const tApp = useTranslations("app");
  const tNav = useTranslations("nav");
  const { user, hydrated, hasToken, logout } = useAuth();
  const router = useRouter();

  const onLogout = () => {
    logout();
    router.push("/");
  };

  return (
    <header className="sticky top-0 z-30 border-b border-neutral-200 bg-white/95 backdrop-blur">
      <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3">
        <Link href="/" className="flex items-baseline gap-2">
          <span className="text-lg font-bold text-primary">{tApp("name")}</span>
          <span className="text-base text-earth">{tApp("nameTamil")}</span>
        </Link>
        <div className="flex items-center gap-3">
          <LanguageSwitcher />
          {hydrated && hasToken && user && (
            <>
              <div className="hidden items-center gap-2 sm:flex">
                <span className="text-sm font-medium text-neutral-800">
                  {user.name}
                </span>
                <RoleBadge
                  role={user.role}
                  isVerifiedAgronomist={user.is_verified_agronomist}
                />
              </div>
              <Button variant="ghost" onClick={onLogout}>
                {tNav("logout")}
              </Button>
            </>
          )}
          {hydrated && !hasToken && (
            <>
              <Link
                href="/login"
                className="text-sm font-medium text-primary hover:underline"
              >
                {tNav("login")}
              </Link>
              <Link
                href="/register"
                className="rounded-md bg-primary px-3 py-1.5 text-sm font-medium text-white hover:bg-primary/90"
              >
                {tNav("register")}
              </Link>
            </>
          )}
        </div>
      </div>
    </header>
  );
}
