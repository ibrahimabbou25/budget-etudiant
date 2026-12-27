"use strict";
const cle = "budget-etudiant-v1";
const format = n => (n / 100).toLocaleString("fr-MA", {minimumFractionDigits: 2, maximumFractionDigits: 2}) + " DH";
const $ = id => document.getElementById(id);
let etat = {budget: 0, depenses: []};
try {
  const sauvegarde = JSON.parse(localStorage.getItem(cle));
  if (sauvegarde && Number.isSafeInteger(sauvegarde.budget) && Array.isArray(sauvegarde.depenses)) etat = sauvegarde;
} catch (_) { $("message").textContent = "Les données enregistrées n'ont pas pu être lues."; }
function montant(texte, zeroPermis) {
  const valeur = texte.trim().replace(",", ".");
  if (!/^\d+(\.\d{1,2})?$/.test(valeur)) throw new Error("Saisissez un montant positif avec au maximum deux décimales.");
  const [entier, fraction = ""] = valeur.split(".");
  const centimes = Number(entier) * 100 + Number(fraction.padEnd(2, "0"));
  if (!Number.isSafeInteger(centimes) || centimes > 100000000000 || (!zeroPermis && centimes === 0)) throw new Error("Saisissez un montant valide et supérieur à zéro pour une dépense.");
  return centimes;
}
function enregistrer() { localStorage.setItem(cle, JSON.stringify(etat)); }
function actualiser() {
  const total = etat.depenses.reduce((s, d) => s + d.montant, 0);
  $("budget-total").textContent = format(etat.budget);
  $("depenses-total").textContent = format(total);
  $("reste").textContent = format(etat.budget - total);
  $("alerte").textContent = etat.budget - total < 0 ? "Attention : budget dépassé !" : "";
  $("liste").replaceChildren();
  $("vide").hidden = etat.depenses.length > 0;
  etat.depenses.forEach((d, i) => {
    const tr = document.createElement("tr");
    [d.categorie, d.description, format(d.montant)].forEach(t => {const td=document.createElement("td");td.textContent=t;tr.appendChild(td)});
    const td=document.createElement("td"), bouton=document.createElement("button");
    bouton.textContent="Supprimer";bouton.className="delete";bouton.setAttribute("aria-label", "Supprimer la dépense " + d.description);
    bouton.addEventListener("click",()=>{etat.depenses.splice(i,1);enregistrer();actualiser()});td.appendChild(bouton);tr.appendChild(td);$("liste").appendChild(tr);
  });
}
$("budget-form").addEventListener("submit", e=>{e.preventDefault();try{etat.budget=montant($("budget").value,true);enregistrer();actualiser();$("message").textContent="";e.target.reset()}catch(err){$("message").textContent=err.message}});
$("depense-form").addEventListener("submit", e=>{e.preventDefault();try{const categorie=$("categorie").value.trim(),description=$("description").value.trim();if(!categorie||!description)throw new Error("La catégorie et la description sont obligatoires.");etat.depenses.push({categorie,description,montant:montant($("montant").value,false)});enregistrer();actualiser();$("message").textContent="";e.target.reset()}catch(err){$("message").textContent=err.message}});
actualiser();
