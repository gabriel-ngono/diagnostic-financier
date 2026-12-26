import catalogue from '../catalogue.json';
import { Entete, Fleche } from '../cadre';
import { Lien } from '../routes';
import { FAMILLES } from './Ratios';

const CONTROLES = [
  ['Les totaux', 'Chaque ligne « Total » est comparée à la somme des lignes au-dessus, colonne par colonne.'],
  ['Les détails', 'Quand un chiffre d\'affaires ou des charges sont suivis de leur détail, le détail doit donner le même montant.'],
  ['Les parts en %', 'Dans un plan de financement, chaque pourcentage est recalculé à partir des montants.'],
  ['Les quantités et les prix', 'Quantité multipliée par prix unitaire doit donner le montant de la ligne.'],
  ['Le résultat et la marge', 'Ventes moins charges, ventes moins achats : le résultat écrit doit suivre.'],
  ['Les impôts et amortissements', 'Quand le taux est écrit dans la ligne, le montant est recalculé.'],
  ['Les calculs dans les phrases', 'Additions, multiplications et divisions écrites dans le texte sont refaites, y compris le retour sur investissement.'],
  ['Les contradictions', 'Un même chiffre annoncé avec deux valeurs différentes est signalé, dans un document ou entre plusieurs.'],
  ['Le montant demandé', 'La somme demandée à la banque doit correspondre à la liste d\'utilisation des fonds.'],
];

export default function Methode() {
  return (
    <>
      <Entete titre="Ce qui est vérifié"><p>Rien n'est deviné : l'outil refait les calculs déjà écrits dans votre document, avec une tolérance de 0,5 % pour les arrondis.</p></Entete>
      <div className="page">
        <section aria-labelledby="t-controles"><h2 id="t-controles">Les contrôles du document</h2><dl className="controles">{CONTROLES.map(([nom, texte]) => <div key={nom}><dt>{nom}</dt><dd>{texte}</dd></div>)}</dl></section>
        <section aria-labelledby="t-15"><h2 id="t-15">Les {catalogue.metrics.length} indicateurs</h2>
          <div className="defile carte" tabIndex={0} role="group" aria-label="Tableau des indicateurs"><table className="tableau"><thead><tr><th scope="col">Indicateur</th><th scope="col">Famille</th><th scope="col">Montants nécessaires</th><th scope="col">À garder en tête</th></tr></thead>
            <tbody>{catalogue.metrics.map((m) => <tr key={m.id}><th scope="row">{m.label}</th><td>{FAMILLES[m.category]}</td><td>{m.needs.join(', ').toLowerCase()}</td><td>{m.caution}</td></tr>)}</tbody></table></div></section>
        <section className="carte" aria-labelledby="t-bornes"><h2 id="t-bornes">Les limites</h2><ul><li>Un document scanné est une image : son texte n'est pas lu.</li><li>Les chiffres reconnus tout seuls doivent être relus avant de calculer les ratios.</li><li>Les repères des indicateurs sont généraux. Ils varient selon le métier, la taille et le pays.</li><li>L'outil ne juge ni vos prix, ni votre marché, ni votre équipe.</li></ul><Lien vers="/verifier" className="bouton">Vérifier un document<Fleche /></Lien></section>
      </div>
    </>
  );
}
