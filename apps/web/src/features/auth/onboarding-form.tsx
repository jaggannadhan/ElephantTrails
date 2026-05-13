"use client";

import { useQuery } from "@tanstack/react-query";
import { useTranslations } from "next-intl";
import { useState } from "react";
import { useForm } from "react-hook-form";

import { Button, Field, Input, Select, Textarea } from "@/components/Field";
import { useRouter } from "@/i18n/navigation";
import { apiFetch } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import type { Crop, UserMe, UserRole } from "@/types/api";

const SELECTABLE_ROLES: UserRole[] = [
  "SUSTAINABLE_LIVING_ENTHUSIAST",
  "ASPIRING_AGRONOMIST",
  "STUDENT",
  "FARMER",
  "AGRONOMIST",
  "RESEARCHER",
  "FPO_OR_NGO",
];

interface OnboardingValues {
  role: UserRole;
  bio: string;
  district: string;
  city: string;
  expertise_tags: string;
  crops_interested: string[];
}

export function OnboardingForm() {
  const t = useTranslations("onboarding");
  const tAuth = useTranslations("auth");
  const tRoles = useTranslations("roles");
  const tCommon = useTranslations("common");
  const { user, refresh } = useAuth();
  const router = useRouter();
  const [submitError, setSubmitError] = useState<string | null>(null);

  const cropsQuery = useQuery<Crop[]>({
    queryKey: ["crops"],
    queryFn: () => apiFetch<Crop[]>("/api/crops", { auth: false }),
  });

  const initialRole: UserRole =
    user?.role && user.role !== "ADMIN" ? user.role : "SUSTAINABLE_LIVING_ENTHUSIAST";

  const {
    register,
    handleSubmit,
    formState: { isSubmitting },
  } = useForm<OnboardingValues>({
    defaultValues: {
      role: initialRole,
      bio: user?.profile?.bio ?? "",
      district: user?.profile?.district ?? "",
      city: user?.profile?.city ?? "",
      expertise_tags: user?.profile?.expertise_tags?.join(", ") ?? "",
      crops_interested: user?.profile?.crops_interested ?? [],
    },
  });

  const onSubmit = async (values: OnboardingValues) => {
    setSubmitError(null);
    try {
      await apiFetch<UserMe>("/api/users/me", {
        method: "PATCH",
        body: {
          role: values.role,
          profile: {
            bio: values.bio || null,
            district: values.district || null,
            city: values.city || null,
            expertise_tags: values.expertise_tags
              .split(",")
              .map((s) => s.trim())
              .filter(Boolean),
            crops_interested: values.crops_interested,
          },
        },
      });
      await refresh();
      router.replace("/home");
    } catch (err) {
      setSubmitError(err instanceof Error ? err.message : "Failed to save");
    }
  };

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-5">
      <Field label={tAuth("role")} required>
        <Select {...register("role")}>
          {SELECTABLE_ROLES.map((role) => (
            <option key={role} value={role}>
              {tRoles(role)}
            </option>
          ))}
        </Select>
      </Field>
      <Field label={t("bioLabel")}>
        <Textarea
          rows={3}
          placeholder={t("bioPlaceholder")}
          {...register("bio")}
        />
      </Field>
      <div className="grid gap-4 sm:grid-cols-2">
        <Field label={t("districtLabel")}>
          <Input placeholder="Thanjavur" {...register("district")} />
        </Field>
        <Field label={t("cityLabel")}>
          <Input placeholder="Kumbakonam" {...register("city")} />
        </Field>
      </div>
      <Field
        label={t("interestsLabel")}
        hint={t("interestsHint")}
      >
        <div className="flex flex-wrap gap-2 rounded-md border border-neutral-200 bg-white p-3">
          {cropsQuery.isPending && (
            <span className="text-sm text-neutral-500">
              {tCommon("loading")}
            </span>
          )}
          {cropsQuery.data?.map((crop) => (
            <label
              key={crop.id}
              className="inline-flex cursor-pointer items-center gap-1.5 rounded-full border border-neutral-200 px-3 py-1 text-sm hover:bg-neutral-50"
            >
              <input
                type="checkbox"
                value={crop.name_en}
                {...register("crops_interested")}
                className="h-3.5 w-3.5"
              />
              <span>{crop.name_en}</span>
              {crop.name_ta && (
                <span className="text-xs text-neutral-500">
                  / {crop.name_ta}
                </span>
              )}
            </label>
          ))}
        </div>
      </Field>
      <Field
        label={t("expertiseLabel")}
        hint={t("expertiseHint")}
      >
        <Input
          placeholder="paddy, soil_health, terrace_gardening"
          {...register("expertise_tags")}
        />
      </Field>
      {submitError && (
        <div className="rounded-md bg-red-50 px-3 py-2 text-sm text-red-700">
          {submitError}
        </div>
      )}
      <div className="flex items-center gap-3">
        <Button type="submit" disabled={isSubmitting}>
          {isSubmitting ? t("saving") : t("save")}
        </Button>
        <button
          type="button"
          onClick={() => router.replace("/home")}
          className="text-sm text-neutral-600 hover:text-neutral-900"
        >
          {t("skipForNow")}
        </button>
      </div>
    </form>
  );
}
