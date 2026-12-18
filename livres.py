"""livres.py : @dataclass (frozen, slots), JSON et comparaison avec namedtuple.

Nécessite Python 3.10+ (slots=True).
"""

import json
from collections import namedtuple
from dataclasses import FrozenInstanceError, asdict, dataclass, replace


# ---------------------------------------------------------------------------
# Classe Livre : immuable, économe en mémoire, comparable, sérialisable
# ---------------------------------------------------------------------------
@dataclass(frozen=True, slots=True)
class Livre:
    titre: str
    auteur: str
    annee: int
    prix: float

    def __post_init__(self):
        # Validation simple (lecture seule : on ne fait que lever des erreurs)
        if self.prix < 0:
            raise ValueError("Le prix doit être positif ou nul.")

    def to_json(self):
        return json.dumps(asdict(self), ensure_ascii=False)

    # Extension 1 : nouveau livre avec un autre prix, l'original reste intact
    def promo(self, prix_reduit):
        return replace(self, prix=prix_reduit)

    # Extension 2 : reconstitution depuis une chaîne JSON
    @classmethod
    def from_json(cls, chaine):
        return cls(**json.loads(chaine))

    # Extension 3 : ordre croissant selon le prix (utilisé par sorted, min, max)
    def __lt__(self, autre):
        if not isinstance(autre, Livre):
            return NotImplemented
        return self.prix < autre.prix


# ---------------------------------------------------------------------------
# Comparaison avec namedtuple
# ---------------------------------------------------------------------------
LivreNT = namedtuple("LivreNT", ["titre", "auteur", "annee", "prix"])


# ---------------------------------------------------------------------------
# Démonstration
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    # Exemple de l'énoncé
    livre = Livre("1984", "George Orwell", 1949, 9.90)
    print(livre.to_json())

    # Immutabilité (frozen=True)
    try:
        livre.prix = 5
    except FrozenInstanceError:
        print("Immuable : FrozenInstanceError")

    # slots=True : pas de __dict__, objets plus légers
    print("Possède un __dict__ :", hasattr(livre, "__dict__"))

    # Extension 1 : promo
    solde = livre.promo(7.5)
    print(solde)
    print("Original inchangé :", livre.prix)

    # Extension 2 : JSON -> Livre
    copie = Livre.from_json(livre.to_json())
    print("Aller-retour JSON identique :", copie == livre)

    # Extension 3 : tri par prix
    petit_prince = Livre("Le Petit Prince", "Antoine de Saint-Exupéry", 1943, 7.50)
    etranger = Livre("L'Étranger", "Albert Camus", 1942, 8.20)
    catalogue = sorted([livre, petit_prince, etranger])
    print(" < ".join(f"{l.titre} ({l.prix})" for l in catalogue))
    print("petit_prince < livre :", petit_prince < livre)

    # Validation
    try:
        Livre("Test", "Anonyme", 2000, -1)
    except ValueError as e:
        print("Erreur:", e)

    # Comparaison avec namedtuple
    nt = LivreNT("1984", "George Orwell", 1949, 9.90)
    print(nt._asdict())
    print("namedtuple == tuple simple :", nt == ("1984", "George Orwell", 1949, 9.9))
    print("dataclass == tuple simple  :", livre == ("1984", "George Orwell", 1949, 9.9))