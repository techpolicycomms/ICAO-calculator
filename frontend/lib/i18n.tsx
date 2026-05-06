"use client";

import { createContext, useContext, useMemo, useState } from "react";

import en from "./locales/en.json";
import fr from "./locales/fr.json";

type Locale = "en" | "fr";

const DICT: Record<Locale, Record<string, string>> = { en, fr };

type I18nContextValue = {
  locale: Locale;
  setLocale: (l: Locale) => void;
  t: (key: string) => string;
};

const I18nContext = createContext<I18nContextValue | undefined>(undefined);

export function I18nProvider({ children }: { children: React.ReactNode }) {
  const [locale, setLocale] = useState<Locale>("en");
  const value = useMemo<I18nContextValue>(
    () => ({
      locale,
      setLocale,
      t: (k: string) => DICT[locale][k] ?? DICT.en[k] ?? k,
    }),
    [locale],
  );
  return <I18nContext.Provider value={value}>{children}</I18nContext.Provider>;
}

export function useI18n(): I18nContextValue {
  const ctx = useContext(I18nContext);
  if (!ctx) throw new Error("useI18n must be used inside <I18nProvider>");
  return ctx;
}
