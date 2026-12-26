// Les boutons répondent à la main : une lueur suit le pointeur, une onde part de l'endroit touché.
// Rien ne bouge si la personne a demandé moins d'animations.
export const calme = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches;
function placer(e) {
  const b = e.target.closest?.('.bouton');
  if (!b) return null;
  const r = b.getBoundingClientRect();
  b.style.setProperty('--x', `${Math.round(e.clientX - r.left)}px`);
  b.style.setProperty('--y', `${Math.round(e.clientY - r.top)}px`);
  return b;
}
export function animerBoutons() {
  document.addEventListener('pointermove', placer, { passive: true });
  document.addEventListener('pointerdown', (e) => {
    const b = placer(e);
    if (!b || b.disabled || calme()) return;
    b.animate([{ transform: 'scale(0)', opacity: 0.38 }, { transform: 'scale(1)', opacity: 0 }], { duration: 620, easing: 'cubic-bezier(.22, 1, .36, 1)', pseudoElement: '::before' });
  }, { passive: true });
}
