import { lazy, Suspense, useEffect } from 'react';
import { Cadre, Entete, Fleche } from './cadre';
import { Dossier } from './dossier';
import Accueil from './pages/Accueil';
import { Lien, useChemin } from './routes';

const PAGES = {
  '/': Accueil,
  '/verifier': lazy(() => import('./pages/Verifier')),
  '/ratios': lazy(() => import('./pages/Ratios')),
  '/analyses': lazy(() => import('./pages/Analyses')),
  '/methode': lazy(() => import('./pages/Methode')),
  '/confidentialite': lazy(() => import('./pages/Confidentialite')),
};

const Perdu = () => (
  <><Entete titre="Cette page n'existe pas"><p>L'adresse est peut-être incomplète, ou la page a changé de place.</p></Entete>
    <div className="page"><Lien vers="/" className="bouton">Revenir à l'accueil<Fleche /></Lien></div></>
);

export default function App() {
  const chemin = useChemin().replace(/(.)\/$/, '$1');
  const Page = PAGES[chemin] ?? Perdu;
  useEffect(() => { window.scrollTo(0, 0); }, [chemin]);
  return <Dossier><Cadre><Suspense fallback={<div className="page attente-page" role="status">Chargement de la page…</div>}><Page /></Suspense></Cadre></Dossier>;
}
