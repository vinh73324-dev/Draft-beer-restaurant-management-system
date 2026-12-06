import { create } from "zustand";
import { persist, createJSONStorage } from "zustand/middleware";
import type { Row } from "../../services/api";
type Store = {
  drafts: Record<string, Row[]>;
  add: (key: string, item: Row) => void;
  update: (key: string, id: number, patch: Row) => void;
  clear: (key: string) => void;
  clearAll: () => void;
};
export const useCart = create<Store>()(
  persist(
    (set) => ({
      drafts: {},
      add: (key, item) =>
        set((s) => {
          const lines = s.drafts[key] || [],
            old = lines.find((x) => x.id === item.id);
          return {
            drafts: {
              ...s.drafts,
              [key]: old
                ? lines.map((x) =>
                    x.id === item.id
                      ? { ...x, qty: Math.min(100, x.qty + 1) }
                      : x,
                  )
                : [...lines, { ...item, qty: 1, note: "" }],
            },
          };
        }),
      update: (key, id, patch) =>
        set((s) => ({
          drafts: {
            ...s.drafts,
            [key]: (s.drafts[key] || [])
              .map((x) => (x.id === id ? { ...x, ...patch } : x))
              .filter((x) => x.qty > 0),
          },
        })),
      clear: (key) => set((s) => ({ drafts: { ...s.drafts, [key]: [] } })),
      clearAll: () => set({ drafts: {} }),
    }),
    {
      name: "hien-drafts",
      storage: createJSONStorage(() => sessionStorage),
      partialize: (s) => ({ drafts: s.drafts }),
    },
  ),
);
