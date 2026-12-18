"""films.py : classe Film (dataclass immuable) et liste de favoris."""

import json
import math
from dataclasses import asdict, dataclass

ANNEE_MIN = 1888  # année du premier film connu


def _exiger_texte(nom, valeur):
    if not isinstance(valeur, str):
        raise TypeError(f"{nom} doit être une chaîne de caractères.")
    if not valeur.strip():
        raise ValueError(f"{nom} ne doit pas être vide.")


@dataclass(frozen=True, slots=True)
class Film:
    titre: str
    realisateur: str
    annee: int
    note: float

    def __post_init__(self):
        _exiger_texte("Le titre", self.titre)
        _exiger_texte("Le réalisateur", self.realisateur)

        if not isinstance(self.annee, int) or isinstance(self.annee, bool):
            raise TypeError("L'année doit être un entier.")
        if self.annee < ANNEE_MIN:
            raise ValueError(f"L'année doit être supérieure ou égale à {ANNEE_MIN}.")

        if not isinstance(self.note, (int, float)) or isinstance(self.note, bool):
            raise TypeError("La note doit être un nombre.")
        if not math.isfinite(self.note) or not 0 <= self.note <= 10:
            raise ValueError("La note doit être comprise entre 0 et 10.")
        # Objet gelé : on passe par object.__setattr__ pour normaliser en float
        object.__setattr__(self, "note", float(self.note))

    def est_classique(self):
        return self.annee < 2000

    def to_json(self):
        return json.dumps(asdict(self), ensure_ascii=False)

    @classmethod
    def from_dict(cls, data):
        if not isinstance(data, dict):
            raise ValueError("Un film doit être décrit par un objet JSON.")
        attendus = {"titre", "realisateur", "annee", "note"}
        if set(data) != attendus:
            raise ValueError(f"Champs attendus : {sorted(attendus)}.")
        return cls(**data)

    @classmethod
    def from_json(cls, chaine):
        if not isinstance(chaine, str):
            raise TypeError("from_json attend une chaîne JSON.")
        return cls.from_dict(json.loads(chaine))  # JSONDecodeError est un ValueError

    # Ordre naturel : par note croissante (utilisé par sorted, min, max)
    def __lt__(self, autre):
        if not isinstance(autre, Film):
            return NotImplemented
        return self.note < autre.note


class Favoris:
    """Liste de films favoris, sérialisable en JSON."""

    def __init__(self, films=None):
        self._films = []
        for film in films or []:
            self.ajouter(film)

    def ajouter(self, film):
        if not isinstance(film, Film):
            raise TypeError("Seuls des objets Film peuvent être ajoutés.")
        if film in self._films:
            raise ValueError("Ce film est déjà dans les favoris.")
        self._films.append(film)

    def retirer(self, film):
        self._films.remove(film)  # ValueError si absent

    def trier(self):
        """Renvoie les films par note croissante, sans modifier la liste."""
        return sorted(self._films)

    def __len__(self):
        return len(self._films)

    def __iter__(self):
        return iter(self._films)

    def __contains__(self, film):
        return film in self._films

    def to_json(self):
        return json.dumps([asdict(f) for f in self._films], ensure_ascii=False)

    @classmethod
    def from_json(cls, chaine):
        if not isinstance(chaine, str):
            raise TypeError("from_json attend une chaîne JSON.")
        data = json.loads(chaine)
        if not isinstance(data, list):
            raise ValueError("Les favoris doivent être décrits par une liste JSON.")
        return cls(Film.from_dict(d) for d in data)


if __name__ == "__main__":
    inception = Film("Inception", "Christopher Nolan", 2010, 8.8)
    parrain = Film("Le Parrain", "Francis Ford Coppola", 1972, 9.2)
    pulp = Film("Pulp Fiction", "Quentin Tarantino", 1994, 8.9)

    print(inception.to_json())
    print("Inception classique :", inception.est_classique())
    print("Le Parrain classique :", parrain.est_classique())

    favoris = Favoris([inception, parrain, pulp])
    print("Favoris :", len(favoris), "film(s)")
    print(" < ".join(f"{f.titre} ({f.note})" for f in favoris.trier()))

    copie = Favoris.from_json(favoris.to_json())
    print("Aller-retour JSON identique :", list(copie) == list(favoris))