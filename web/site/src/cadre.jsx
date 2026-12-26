import { ArrowRight, Calculator, FileSearch, FolderClock, ListChecks } from 'lucide-react';
import { useEffect, useRef } from 'react';
import { Lien, useChemin } from './routes';
import { PetitBureau } from './scene';

export const Marque = () => <><img src="/icone.svg" alt="" width="36" height="36" /><span>Diagnostic financier</span></>;
const PAGES = [['/verifier', 'Vérifier', FileSearch], ['/ratios', 'Ratios', Calculator], ['/analyses', 'Mes analyses', FolderClock], ['/methode', 'Méthode', ListChecks]];

export function Cadre({ children }) {
  const chemin = useChemin();
  return (
    <>
      <a className="saut" href="#contenu">Aller au contenu</a>
      <header className="barre"><div>
        <Lien vers="/" className="marque"><Marque /></Lien>
        <nav aria-label="Pages du site">{PAGES.map(([vers, nom, Icone]) => <Lien key={vers} vers={vers}><Icone size={20} aria-hidden="true" /><span>{nom}</span></Lien>)}</nav>
        {chemin !== '/verifier' && <Lien vers="/verifier" className="bouton laiton petit cacher-petit">Vérifier mon document</Lien>}
      </div></header>
      <main id="contenu" tabIndex={-1}>{children}</main>
      <footer className="pied"><div>
        <p className="marque"><Marque /></p>
        <p>Une aide à la relecture. Elle ne remplace ni un expert-comptable, ni l'avis de la banque.</p>
        <nav aria-label="Informations"><Lien vers="/methode">Ce qui est vérifié</Lien><Lien vers="/confidentialite">Vos documents et vos données</Lien><Lien vers="/analyses">Mes analyses</Lien></nav>
      </div></footer>
    </>
  );
}

/** Titre d'une page intérieure, sur le bureau éclairé. Le titre reçoit le focus au changement de page. */
export function Entete({ titre, children }) {
  const h1 = useRef(null);
  useEffect(() => { document.title = `${titre}, Diagnostic financier`; h1.current?.focus({ preventScroll: true }); }, [titre]);
  return <div className="entete"><div><div className="entete-texte"><h1 ref={h1} tabIndex={-1}>{titre}</h1>{children}</div><PetitBureau /></div></div>;
}

export const Fleche = () => <ArrowRight size={20} aria-hidden="true" className="avance" />;
