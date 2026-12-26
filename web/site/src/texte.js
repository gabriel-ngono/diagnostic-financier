/** Un montant, un pourcentage ou un mot entre guillemets ne se coupe pas en fin de ligne. */
export const insecable = (t) => t.replace(/(\d) (?=\d{3}(?!\d))/g, '$1\u00a0').replace(/(page|ligne|colonne|tableau) (?=\d)/gi, '$1\u00a0').replace(/« /g, '«\u00a0').replace(/ (?=[»:;!?%])/g, '\u00a0');
