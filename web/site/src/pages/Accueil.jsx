import { Check, FileCheck2, Laptop, Lightbulb, LightbulbOff, Send } from 'lucide-react';
import { useEffect, useRef, useState } from 'react';
import { Fleche } from '../cadre';
import exemples from '../exemples.json';
import { aller, Lien } from '../routes';
import { insecable } from '../texte';
import { Banque, Cercle, Extrait, Lampe } from '../scene';

const fr = (n) => n.toLocaleString('fr-FR').replace(/[\u202f\u00a0]/g, ' ');
const lire = (t) => Number(t.replace(/\D/g, '') || 0);
const DEPART = [['Four à pain', 4500000], ['Pétrin', 1200000], ['Vitrine', 850000]];

/** Un vrai petit budget : le visiteur change un montant, le calcul se refait aussitôt. Même tolérance que le moteur (0,5 %). */
function Budget({ allumee }) {
  const [postes, setPostes] = useState(DEPART.map(([, m]) => fr(m)));
  const [total, setTotal] = useState(fr(7050000));
  const somme = postes.reduce((s, m) => s + lire(m), 0);
  const juste = Math.abs(somme - lire(total)) <= Math.max(somme, lire(total)) * 0.005;
  const saisir = (poser) => (e) => poser(lire(e.target.value) ? fr(lire(e.target.value.slice(0, 16))) : '');
  return (
    <div className={`feuille budget ${allumee ? '' : 'eteinte'}`}>
      <p className="feuille-titre">Investissements</p>
      <table>
        <caption className="cache">Exemple de budget à corriger</caption>
        <thead><tr><th scope="col">Poste</th><th scope="col">Montant (FCFA)</th></tr></thead>
        <tbody>{DEPART.map(([nom], i) => (
          <tr key={nom}><th scope="row">{nom}</th><td><input inputMode="numeric" aria-label={`Montant : ${nom}`} value={postes[i]} onChange={saisir((v) => setPostes(postes.map((p, k) => (k === i ? v : p))))} /></td></tr>
        ))}</tbody>
        <tfoot><tr><th scope="row">Total</th><td><span className={juste ? '' : 'entoure'}><input inputMode="numeric" aria-label="Montant : total" aria-describedby="verdict" value={total} onChange={saisir(setTotal)} />{!juste && <Cercle key="c" />}</span></td></tr></tfoot>
      </table>
      <p id="verdict" className={`verdict ${juste ? 'bon' : ''}`} role="status">
        {juste ? <span className="tampon"><Check size={20} aria-hidden="true" />Le compte est bon</span>
          : <><span className="stylo" aria-hidden="true">{fr(somme)} !</span><span>{insecable(`« Total » affiche ${fr(lire(total))}, mais les lignes au-dessus font ${fr(somme)}.`)}</span></>}
      </p>
    </div>
  );
}

function Exemples() {
  const [choisi, setChoisi] = useState(0);
  const onglets = useRef([]);
  const ex = exemples[choisi];
  const clavier = (e) => {
    const pas = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1 }[e.key];
    if (!pas) return;
    e.preventDefault();
    const n = (choisi + pas + exemples.length) % exemples.length;
    setChoisi(n);
    onglets.current[n].focus();
  };
  return (
    <div className="erreurs">
      <div role="tablist" aria-label="Erreurs que l'outil sait trouver" aria-orientation="vertical" onKeyDown={clavier}>
        {exemples.map((x, i) => <button key={x.title} ref={(b) => { onglets.current[i] = b; }} type="button" role="tab" id={`erreur-${i}`} aria-selected={i === choisi} aria-controls="erreur-vue" tabIndex={i === choisi ? 0 : -1} onClick={() => setChoisi(i)}>{x.title}</button>)}
      </div>
      <div id="erreur-vue" role="tabpanel" aria-labelledby={`erreur-${choisi}`} tabIndex={0} className="feuille erreurs-vue" key={choisi}>
        <Extrait lignes={ex.excerpt} lieu={ex.where} />
        <p className="constat-texte">{insecable(ex.message)}</p>
      </div>
    </div>
  );
}

export default function Accueil() {
  const [allumee, setAllumee] = useState(false);
  useEffect(() => { document.title = 'Diagnostic financier : vérifiez votre business plan avant la banque'; const t = setTimeout(() => setAllumee(true), 350); return () => clearTimeout(t); }, []);
  return (
    <>
      <section className={`hero ${allumee ? 'allumee' : ''}`}><div>
        <Banque />
        <div className="hero-texte">
          <h1>Vérifiez votre business plan avant la banque</h1>
          <p>Déposez votre document. L'outil refait les calculs, montre les chiffres qui se contredisent et vous dit où les corriger.</p>
          <div className="boutons">
            <Lien vers="/verifier" className="bouton laiton">Vérifier mon document<Fleche /></Lien>
            <button type="button" className="bouton verre" onClick={() => { sessionStorage.setItem('essai', '1'); aller('/verifier'); }}>Essayer avec un exemple</button>
          </div>
          <p className="hero-note"><Laptop size={20} aria-hidden="true" />Gratuit, sans compte. Votre document reste sur votre appareil.</p>
        </div>
        <div className="scene">
          <Lampe />
          <button type="button" className="tirette" aria-pressed={allumee} onClick={() => setAllumee(!allumee)}>{allumee ? <Lightbulb size={18} aria-hidden="true" /> : <LightbulbOff size={18} aria-hidden="true" />}<span className="cache">Lampe allumée</span></button>
          <Budget allumee={allumee} />
          <p className="invite">Ce total est faux. Corrigez-le.</p>
        </div>
      </div></section>

      <section className="bloc" aria-labelledby="t-erreurs">
        <h2 id="t-erreurs">Les erreurs qu'un banquier voit, trouvées avant lui</h2>
        <p className="chapeau">Six exemples pris dans des documents d'essai. À chaque fois, l'outil montre la ligne et le bon calcul.</p>
        <Exemples />
      </section>

      <section className="bloc" aria-labelledby="t-etapes">
        <h2 id="t-etapes">Du document à la correction</h2>
        <ol className="etapes">
          <li><h3>Déposez</h3><p>Un PDF, un Word, un Excel, un CSV ou un simple texte. Plusieurs documents à la fois si vous voulez les comparer.</p></li>
          <li><h3>Corrigez</h3><p>Chaque point indique la page ou la ligne. Cochez-le une fois corrigé, ou emportez la liste en Word.</p></li>
          <li><h3>Allez plus loin</h3><p>Avec un bilan, calculez jusqu'à 15 indicateurs que la banque regarde : liquidité, endettement, rentabilité.</p></li>
        </ol>
      </section>

      <section className="nuit" aria-labelledby="t-prive"><div>
        <div>
          <h2 id="t-prive">Votre document ne quitte pas votre bureau</h2>
          <p>Un business plan contient vos revenus, vos dettes, vos projets. Ici, c'est votre navigateur qui fait le travail : le fichier n'est envoyé à personne.</p>
          <Lien vers="/confidentialite" className="lien">Voir ce qui est gardé et ce qui est transmis</Lien>
        </div>
        <ul>
          <li><FileCheck2 size={26} aria-hidden="true" /><span><strong>Le document</strong> est lu sur votre appareil, puis oublié.</span></li>
          <li><Laptop size={26} aria-hidden="true" /><span><strong>Vos analyses</strong> restent dans ce navigateur. Vous les effacez quand vous voulez.</span></li>
          <li><Send size={26} aria-hidden="true" /><span><strong>Un résumé des ratios</strong>, sans fichier ni nom, n'est transmis que si vous laissez la case cochée.</span></li>
        </ul>
      </div></section>

      <section className="bloc limites" aria-labelledby="t-limites">
        <h2 id="t-limites">Ce que l'outil ne fait pas</h2>
        <p>Il ne juge pas vos hypothèses : un prix trop optimiste ou un marché mal estimé lui échappent. Il ne lit pas encore les documents scannés, qui sont des images. Et s'il ne trouve rien, cela ne prouve pas que tout est juste. Faites relire votre projet par une personne du métier.</p>
        <Lien vers="/verifier" className="bouton">Vérifier mon document<Fleche /></Lien>
      </section>
    </>
  );
}
