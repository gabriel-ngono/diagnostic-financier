import { useSyncExternalStore } from 'react';

const abonner = (f) => { window.addEventListener('popstate', f); return () => window.removeEventListener('popstate', f); };
export const useChemin = () => useSyncExternalStore(abonner, () => location.pathname);

export function aller(vers) {
  if (vers !== location.pathname) history.pushState({}, '', vers);
  window.dispatchEvent(new PopStateEvent('popstate'));
}

export function Lien({ vers, ...props }) {
  const actif = useChemin() === vers;
  return <a href={vers} aria-current={actif ? 'page' : undefined} {...props} onClick={(e) => { if (e.metaKey || e.ctrlKey || e.shiftKey || e.button) return; e.preventDefault(); aller(vers); }} />;
}
