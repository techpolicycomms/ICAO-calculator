"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { Moon, Sun, Globe, LogOut } from "lucide-react";
import { useTheme } from "next-themes";

import { Button } from "@/components/ui/button";
import { useAuth } from "@/lib/auth";
import { useI18n } from "@/lib/i18n";
import { cn } from "@/lib/utils";

const NAV = [
  { href: "/dashboard", key: "nav.dashboard" },
  { href: "/inventories", key: "nav.inventories" },
  { href: "/calc", key: "nav.quickcalc" },
  { href: "/charter", key: "nav.charter" },
  { href: "/transition", key: "nav.transition" },
  { href: "/reference/airports", key: "nav.reference" },
  { href: "/admin/users", key: "nav.admin" },
  { href: "/docs/methodology", key: "nav.docs" },
] as const;

export function SiteShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const { t, locale, setLocale } = useI18n();
  const { theme, setTheme } = useTheme();
  const { session, logout } = useAuth();

  return (
    <div className="flex min-h-screen flex-col">
      <header className="border-b border-slate-200 dark:border-slate-800">
        <div className="mx-auto flex h-14 max-w-7xl items-center gap-6 px-4">
          <Link href="/dashboard" className="text-sm font-semibold tracking-tight">
            {t("app.name")}
          </Link>
          <nav className="flex items-center gap-1">
            {NAV.map((item) => (
              <Link
                key={item.href}
                href={item.href}
                className={cn(
                  "rounded-md px-3 py-1.5 text-sm transition-colors",
                  pathname.startsWith(item.href)
                    ? "bg-slate-100 text-slate-900 dark:bg-slate-800 dark:text-slate-100"
                    : "text-slate-600 hover:text-slate-900 dark:text-slate-400 dark:hover:text-slate-100",
                )}
              >
                {t(item.key)}
              </Link>
            ))}
          </nav>
          <div className="ml-auto flex items-center gap-2">
            <Button variant="ghost" size="icon" aria-label="Toggle theme" onClick={() => setTheme(theme === "dark" ? "light" : "dark")}>
              {theme === "dark" ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
            </Button>
            <Button variant="ghost" size="sm" onClick={() => setLocale(locale === "en" ? "fr" : "en")} className="gap-1">
              <Globe className="h-4 w-4" /> {locale.toUpperCase()}
            </Button>
            {session ? (
              <Button variant="ghost" size="icon" aria-label="Sign out" onClick={logout}>
                <LogOut className="h-4 w-4" />
              </Button>
            ) : (
              <Button asChild size="sm">
                <Link href="/login">{t("auth.signin")}</Link>
              </Button>
            )}
          </div>
        </div>
      </header>
      <main className="flex-1 bg-slate-50/50 dark:bg-slate-950">
        {children}
      </main>
      <footer className="border-t border-slate-200 px-4 py-4 text-center text-xs text-slate-500 dark:border-slate-800 dark:text-slate-400">
        {t("auth.disclaimer")} · AGPL-3.0
      </footer>
    </div>
  );
}
