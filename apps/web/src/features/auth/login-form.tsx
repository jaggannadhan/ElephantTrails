"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useTranslations } from "next-intl";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { Button, Field, Input } from "@/components/Field";
import { useRouter } from "@/i18n/navigation";
import { ApiError } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

const loginSchema = z.object({
  email: z.string().email(),
  password: z.string().min(1),
});

type LoginValues = z.infer<typeof loginSchema>;

export function LoginForm() {
  const t = useTranslations("auth");
  const tCommon = useTranslations("common");
  const tErrors = useTranslations("errors");
  const { login } = useAuth();
  const router = useRouter();
  const [submitError, setSubmitError] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<LoginValues>({
    resolver: zodResolver(loginSchema),
    defaultValues: { email: "", password: "" },
  });

  const onSubmit = async (values: LoginValues) => {
    setSubmitError(null);
    try {
      const user = await login(values.email, values.password);
      router.replace(user.profile?.district ? "/home" : "/onboarding");
    } catch (err) {
      if (err instanceof ApiError && err.status === 401) {
        setSubmitError(t("errorInvalidCredentials"));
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
      <Field
        label={t("email")}
        required
        error={errors.email?.message}
      >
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
      >
        <Input
          type="password"
          autoComplete="current-password"
          {...register("password")}
        />
      </Field>
      {submitError && (
        <div className="rounded-md bg-red-50 px-3 py-2 text-sm text-red-700">
          {submitError}
        </div>
      )}
      <Button type="submit" disabled={isSubmitting} className="w-full">
        {isSubmitting ? t("loggingIn") : t("submitLogin")}
      </Button>
    </form>
  );
}
