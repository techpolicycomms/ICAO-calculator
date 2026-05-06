import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatCo2(kg: number | null | undefined): string {
  if (kg == null) return "—";
  if (kg >= 1_000_000) return `${(kg / 1_000_000).toFixed(2)} kt CO₂`;
  if (kg >= 1_000) return `${(kg / 1_000).toFixed(2)} t CO₂`;
  return `${kg.toFixed(1)} kg CO₂`;
}

export function formatNumber(n: number | null | undefined, digits = 0): string {
  if (n == null) return "—";
  return new Intl.NumberFormat(undefined, { maximumFractionDigits: digits }).format(n);
}
