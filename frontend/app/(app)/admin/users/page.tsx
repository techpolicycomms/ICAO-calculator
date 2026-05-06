"use client";

import { useEffect, useState } from "react";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { apiFetch } from "@/lib/api";

type User = { id: string; email: string; role: string; is_active: boolean };

export default function UsersAdmin() {
  const [items, setItems] = useState<User[]>([]);
  useEffect(() => { apiFetch<User[]>("/v1/admin/users").then(setItems).catch(() => undefined); }, []);

  return (
    <div className="mx-auto max-w-3xl px-4 py-8">
      <h1 className="text-3xl font-semibold tracking-tight">Team</h1>
      <Card className="mt-6">
        <CardHeader><CardTitle>Members</CardTitle></CardHeader>
        <CardContent>
          {items.length === 0 ? <p className="text-sm text-slate-500">No team members yet.</p> : (
            <table className="w-full text-sm">
              <thead className="text-left text-slate-500"><tr><th>Email</th><th>Role</th><th>Status</th></tr></thead>
              <tbody>
                {items.map((u) => (
                  <tr key={u.id} className="border-t border-slate-200 dark:border-slate-800">
                    <td className="py-1">{u.email}</td>
                    <td>{u.role}</td>
                    <td>{u.is_active ? "active" : "disabled"}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
