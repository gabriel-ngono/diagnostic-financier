import { createContext, useCallback, useContext, useMemo, useRef, useState } from 'react';
import { garder } from './analyses';
import { comparer, lireDocument } from './moteur';

const Contexte = createContext(null);
export const useDossier = () => useContext(Contexte);
const VIDE = { id: null, noms: [], lus: [], constats: [], chiffres: [], corriges: [], saisie: {}, resultat: null };
/** Ce qui part dans les documents Word : les points qui restent, ou tous s'ils sont déjà cochés. */
export function aCorriger({ constats, corriges }) {
  const restants = constats.filter((c) => !corriges.includes(c.cle));
  return (restants.length ? restants : constats).map(({ message, where, source }) => ({ message, where, source }));
}
const cle = (c) => `${c.source}|${c.where}|${c.message}`;

/** Le document en cours : gardé d'une page à l'autre tant que l'onglet est ouvert. */
export function Dossier({ children }) {
  const [d, setD] = useState(VIDE);
  const [attente, setAttente] = useState('');
  const [refus, setRefus] = useState([]);
  const dernier = useRef(d);
  dernier.current = d;

  const changer = useCallback((patch, sauver = false) => {
    const suite = { ...dernier.current, ...patch };
    dernier.current = suite;
    setD(suite);
    if (!sauver) return true;
    const { id, noms, constats, corriges, saisie, chiffres, resultat } = suite;
    return garder({ id, date: new Date().toISOString(), noms, constats, corriges, saisie, chiffres, resultat });
  }, []);

  const ajouter = useCallback(async (fichiers) => {
    const erreurs = [];
    const nouveaux = [];
    setRefus([]);
    for (const f of fichiers) {
      setAttente('Ouverture du document…');
      try { nouveaux.push(await lireDocument(f, setAttente)); } catch (e) { erreurs.push({ nom: f.name, message: e.message }); }
    }
    try {
      if (nouveaux.length) {
        // Une ancienne analyse rouverte n'a plus son document : un nouveau dépôt ouvre une nouvelle analyse, sans écraser l'ancienne.
        const avant = dernier.current.noms.length && !dernier.current.lus.length ? VIDE : dernier.current;
        const lus = [...avant.lus.filter((l) => !nouveaux.some((n) => n.filename === l.filename)), ...nouveaux];
        const { findings, figures } = await comparer(lus);
        // Une case que la personne a corrigée elle-même n'est pas écrasée par le document suivant.
        const proposes = Object.fromEntries(figures.map((x) => [x.field, x.amount]));
        const anciens = Object.fromEntries(avant.chiffres.map((x) => [x.field, x.amount]));
        const saisie = { ...proposes };
        for (const [k, v] of Object.entries(avant.saisie)) if (v !== (anciens[k] ?? '')) saisie[k] = v;
        const constats = findings.map((c) => ({ ...c, cle: cle(c) }));
        changer({ id: avant.id ?? crypto.randomUUID(), lus, noms: lus.map((l) => l.filename), constats, chiffres: figures, saisie, resultat: null, corriges: avant.corriges.filter((k) => constats.some((c) => c.cle === k)) }, true);
      }
    } catch (e) { erreurs.push({ nom: '', message: e.message }); }
    setAttente('');
    setRefus(erreurs);
    return erreurs.length === 0;
  }, [changer]);

  const valeur = useMemo(() => ({
    ...d, attente, refus, ajouter, changer,
    recommencer: () => { changer(VIDE); setRefus([]); },
    rouvrir: (a) => { changer({ ...VIDE, ...a, lus: [] }); setRefus([]); },
    basculer: (k) => changer({ corriges: dernier.current.corriges.includes(k) ? dernier.current.corriges.filter((x) => x !== k) : [...dernier.current.corriges, k] }, true),
  }), [d, attente, refus, ajouter, changer]);
  return <Contexte value={valeur}>{children}</Contexte>;
}
