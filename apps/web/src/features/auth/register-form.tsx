"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useTranslations } from "next-intl";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { Button, Field, Input, Select } from "@/components/Field";
import { useRouter } from "@/i18n/navigation";
import { ApiError } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

const registerSchema = z.object({
  name: z.string().min(1).max(200),
  email: z.string().email(),
  password: z.string().min(8).max(128),
  preferred_language: z.enum(["en", "ta"]),
});

type RegisterValues = z.infer<typeof registerSchema>;

export function RegisterForm() {
  const t = useTranslations("auth");
  const tLanguages = useTranslations("languages");
  const tErrors = useTranslations("errors");
  const { register: registerUser } = useAuth();
  const router = useRouter();
  const [submitError, setSubmitError] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<RegisterValues>({
    resolver: zodResolver(registerSchema),
    defaultValues: {
      name: "",
      email: "",
      password: "",
      preferred_language: "en",
    },
  });

  const onSubmit = async (values: RegisterValues) => {
    setSubmitError(null);
    try {
      // Role is intentionally omitted; the API defaults new accounts to
      // SUSTAINABLE_LIVING_ENTHUSIAST. Users pick their role during
      // onboarding (district + crops) where they have more context.
      await registerUser(values);
      router.replace("/onboarding");
    } catch (err) {
      if (err instanceof ApiError && err.status === 409) {
        setSubmitError(t("errorEmailExists"));
      } else if (err instanceof ApiError) {
        setSubmitError(err.message || t("errorGeneric"));
      } else if (err instanceof TypeError) {
        setSubmitError(tErrors("network"));
      } else {
        setSubmitError(t("errorGeneric"));
      }
    }
  };

  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
      <Field label={t("name")} required error={errors.name?.message}>
        <Input
          autoComplete="name"
          {...register("name")}
        />
      </Field>
      <Field label={t("email")} required error={errors.email?.message}>
        <Input
          type="email"
          autoComplete="email"
          {...register("email")}
        />
      </Field>
      <Field
        label={t("password")}
        required
        error={errors.password?.message}
        hint="Minimum 8 characters."
      >
        <Input
          type="password"
          autoComplete="new-password"
          {...register("password")}
        />
      </Field>
      <Field
        label={t("language")}
        error={errors.preferred_language?.message}
      >
        <Select {...register("preferred_language")}>
          <option value="en">{tLanguages("en")}</option>
          <option value="ta">{tLanguages("ta")}</option>
        </Select>
      </Field>
      {submitError && (
        <div className="rounded-md bg-red-50 px-3 py-2 text-sm text-red-700">
          {submitError}
        </div>
      )}
      <Button type="submit" disabled={isSubmitting} className="w-full">
        {isSubmitting ? t("creatingAccount") : t("submitRegister")}
      </Button>
    </form>
  );
}
