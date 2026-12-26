import { Entete } from '../cadre';
import { Lien } from '../routes';

export default function Confidentialite() {
  return (
    <>
      <Entete titre="Vos documents et vos données"><p>Ce site n'a ni compte, ni publicité, ni mesure d'audience, et ne dépose aucun cookie.</p></Entete>
      <div className="page prose">
        <section><h2>Votre document</h2><p>Il est ouvert et lu par votre navigateur, sur votre appareil. Il n'est envoyé à aucun serveur et n'est pas gardé : fermez l'onglet, il est oublié.</p></section>
        <section><h2>Vos analyses</h2><p>Le nom du fichier, les points trouvés, les montants saisis et les résultats sont gardés dans ce navigateur pour que vous puissiez reprendre plus tard. Les 30 dernières analyses sont conservées. Sur un ordinateur partagé, effacez-les en partant.</p><Lien vers="/analyses" className="bouton second">Voir et effacer mes analyses</Lien></section>
        <section><h2>Ce qui est transmis</h2><p>Quand vous calculez les ratios avec la case « Transmettre » cochée, le responsable du site reçoit la date, les indicateurs calculés et les alertes. Il ne reçoit ni votre fichier, ni son nom, ni les montants que vous avez saisis. Certains indicateurs sont toutefois des montants, comme le besoin en fonds de roulement. Décochez la case pour ne rien transmettre.</p></section>
        <section><h2>Les services utilisés</h2><p>Le site est hébergé par Netlify. Le moteur de calcul est téléchargé depuis jsDelivr, un service public de distribution de logiciels libres. Comme pour toute page web, ces deux services voient l'adresse internet de votre appareil. Votre document ne leur est pas transmis.</p></section>
      </div>
    </>
  );
}
