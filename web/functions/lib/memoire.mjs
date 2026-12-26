/** Remplace le stockage de Netlify pour les essais sur l'ordinateur et les tests. */
export function creerMemoire() {
  const donnees = new Map();
  return {
    donnees,
    list: async ({ prefix = "" } = {}) => ({ blobs: [...donnees.keys()].filter((k) => k.startsWith(prefix)).map((key) => ({ key })) }),
    get: async (k) => donnees.get(k) ?? null,
    setJSON: async (k, v) => void donnees.set(k, structuredClone(v)),
    delete: async (k) => void donnees.delete(k),
  };
}
