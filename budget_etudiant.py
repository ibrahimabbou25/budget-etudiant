"""Mini application de suivi d'un budget étudiant (Python 3, sans dépendances)."""

import json
from decimal import Decimal, InvalidOperation
from pathlib import Path


FICHIER_DONNEES = Path(__file__).with_name("budget_etudiant.json")


def nouveau_budget():
    return {"budget_centimes": 0, "depenses": []}


def charger_donnees():
    if not FICHIER_DONNEES.exists():
        return nouveau_budget()
    try:
        with FICHIER_DONNEES.open("r", encoding="utf-8") as fichier:
            donnees = json.load(fichier)
        if not isinstance(donnees["budget_centimes"], int):
            raise ValueError("budget invalide")
        if not isinstance(donnees["depenses"], list):
            raise ValueError("liste de dépenses invalide")
        return donnees
    except (OSError, json.JSONDecodeError, KeyError, ValueError) as erreur:
        raise ValueError(
            f"Impossible de lire {FICHIER_DONNEES.name} : {erreur}. "
            "Le fichier n'a pas été modifié."
        ) from erreur


def sauvegarder_donnees(donnees):
    with FICHIER_DONNEES.open("w", encoding="utf-8") as fichier:
        json.dump(donnees, fichier, ensure_ascii=False, indent=2)


def montant_en_centimes(texte):
    try:
        montant = Decimal(texte.strip().replace(",", "."))
    except InvalidOperation as erreur:
        raise ValueError("Saisissez un montant valide, par exemple 12,50.") from erreur
    if not montant.is_finite() or montant < 0 or montant.as_tuple().exponent < -2:
        raise ValueError("Le montant doit être positif avec au plus deux décimales.")
    return int(montant * 100)


def afficher_montant(centimes):
    return f"{centimes / 100:.2f} DH"


def afficher_resume(donnees):
    total = sum(depense["montant_centimes"] for depense in donnees["depenses"])
    reste = donnees["budget_centimes"] - total
    print(f"Budget : {afficher_montant(donnees['budget_centimes'])}")
    print(f"Dépenses : {afficher_montant(total)}")
    print(f"Reste : {afficher_montant(reste)}")
    if reste < 0:
        print("Attention : budget dépassé !")


def afficher_depenses(donnees):
    if not donnees["depenses"]:
        print("Aucune dépense enregistrée.")
        return
    for depense in donnees["depenses"]:
        print(
            f"{depense['id']}. {depense['categorie']} - "
            f"{depense['description']} : "
            f"{afficher_montant(depense['montant_centimes'])}"
        )


def definir_budget(donnees):
    try:
        centimes = montant_en_centimes(input("Nouveau budget (DH) : "))
    except ValueError as erreur:
        print(erreur)
        return
    donnees["budget_centimes"] = centimes
    sauvegarder_donnees(donnees)
    print("Budget enregistré.")


def ajouter_depense(donnees):
    categorie = input("Catégorie (ex. repas, transport, courses) : ").strip()
    description = input("Description : ").strip()
    if not categorie or not description:
        print("La catégorie et la description ne peuvent pas être vides.")
        return
    try:
        centimes = montant_en_centimes(input("Montant (DH) : "))
    except ValueError as erreur:
        print(erreur)
        return
    if centimes == 0:
        print("Une dépense doit être supérieure à 0 DH.")
        return
    nouvel_id = max((d["id"] for d in donnees["depenses"]), default=0) + 1
    donnees["depenses"].append(
        {
            "id": nouvel_id,
            "categorie": categorie,
            "description": description,
            "montant_centimes": centimes,
        }
    )
    sauvegarder_donnees(donnees)
    print("Dépense ajoutée.")


def supprimer_depense(donnees):
    afficher_depenses(donnees)
    if not donnees["depenses"]:
        return
    try:
        identifiant = int(input("Numéro de la dépense à supprimer : "))
    except ValueError:
        print("Saisissez un numéro valide.")
        return
    for index, depense in enumerate(donnees["depenses"]):
        if depense["id"] == identifiant:
            del donnees["depenses"][index]
            sauvegarder_donnees(donnees)
            print("Dépense supprimée.")
            return
    print("Aucune dépense ne correspond à ce numéro.")


def main():
    try:
        donnees = charger_donnees()
    except ValueError as erreur:
        print(erreur)
        return
    while True:
        print("\n=== Budget Étudiant ===")
        print("1. Définir le budget")
        print("2. Ajouter une dépense")
        print("3. Voir les dépenses")
        print("4. Voir le total et le reste")
        print("5. Supprimer une dépense")
        print("6. Quitter")
        choix = input("Votre choix : ").strip()
        if choix == "1":
            definir_budget(donnees)
        elif choix == "2":
            ajouter_depense(donnees)
        elif choix == "3":
            afficher_depenses(donnees)
        elif choix == "4":
            afficher_resume(donnees)
        elif choix == "5":
            supprimer_depense(donnees)
        elif choix == "6":
            print("À bientôt !")
            break
        else:
            print("Choisissez un numéro de 1 à 6.")


if __name__ == "__main__":
    main()
