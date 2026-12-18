"""test_films.py : tests unitaires de films.py."""

import json
import unittest
from dataclasses import FrozenInstanceError

from films import Favoris, Film


def film_valide(**surcharge):
    donnees = dict(titre="Inception", realisateur="Christopher Nolan", annee=2010, note=8.8)
    donnees.update(surcharge)
    return Film(**donnees)


class TestCreation(unittest.TestCase):
    def test_film_valide(self):
        f = film_valide()
        self.assertEqual((f.titre, f.annee, f.note), ("Inception", 2010, 8.8))

    def test_note_entiere_convertie_en_float(self):
        f = film_valide(note=8)
        self.assertEqual(f.note, 8.0)
        self.assertIsInstance(f.note, float)

    def test_bornes_note_acceptees(self):
        self.assertEqual(film_valide(note=0).note, 0.0)
        self.assertEqual(film_valide(note=10).note, 10.0)

    def test_note_hors_bornes(self):
        for note in (-0.1, 10.1, 100, float("nan"), float("inf")):
            with self.subTest(note=note):
                with self.assertRaises(ValueError):
                    film_valide(note=note)

    def test_types_invalides(self):
        cas = [
            dict(titre=None), dict(titre=123),
            dict(realisateur=None), dict(realisateur=42),
            dict(annee="2010"), dict(annee=2010.5), dict(annee=None), dict(annee=True),
            dict(note="8"), dict(note=None), dict(note=True),
        ]
        for surcharge in cas:
            with self.subTest(surcharge=surcharge):
                with self.assertRaises(TypeError):
                    film_valide(**surcharge)

    def test_textes_vides(self):
        for surcharge in (dict(titre=""), dict(titre="   "), dict(realisateur="")):
            with self.subTest(surcharge=surcharge):
                with self.assertRaises(ValueError):
                    film_valide(**surcharge)

    def test_annee_trop_ancienne(self):
        with self.assertRaises(ValueError):
            film_valide(annee=1800)
        with self.assertRaises(ValueError):
            film_valide(annee=-5)


class TestImmuabiliteEtSlots(unittest.TestCase):
    def test_immuable(self):
        f = film_valide()
        with self.assertRaises(FrozenInstanceError):
            f.note = 5

    def test_pas_de_dict(self):
        self.assertFalse(hasattr(film_valide(), "__dict__"))

    def test_egalite_et_hachage(self):
        self.assertEqual(film_valide(), film_valide())
        self.assertEqual(len({film_valide(), film_valide()}), 1)


class TestMethodes(unittest.TestCase):
    def test_est_classique(self):
        self.assertTrue(film_valide(annee=1972).est_classique())
        self.assertTrue(film_valide(annee=1999).est_classique())
        self.assertFalse(film_valide(annee=2000).est_classique())
        self.assertFalse(film_valide(annee=2010).est_classique())

    def test_to_json(self):
        f = film_valide(titre="Les Évadés")
        texte = f.to_json()
        self.assertIn("Les Évadés", texte)  # ensure_ascii=False
        self.assertEqual(
            json.loads(texte),
            {"titre": "Les Évadés", "realisateur": "Christopher Nolan",
             "annee": 2010, "note": 8.8},
        )


class TestOrdre(unittest.TestCase):
    def setUp(self):
        self.bas = film_valide(titre="A", note=5.0)
        self.moyen = film_valide(titre="B", note=7.5)
        self.haut = film_valide(titre="C", note=9.0)

    def test_tri_par_note(self):
        self.assertEqual(sorted([self.haut, self.bas, self.moyen]),
                         [self.bas, self.moyen, self.haut])

    def test_min_max(self):
        films = [self.moyen, self.haut, self.bas]
        self.assertIs(min(films), self.bas)
        self.assertIs(max(films), self.haut)

    def test_comparaison_avec_autre_type(self):
        with self.assertRaises(TypeError):
            self.bas < 5


class TestFromJson(unittest.TestCase):
    def test_aller_retour(self):
        f = film_valide(titre="Les Évadés")
        self.assertEqual(Film.from_json(f.to_json()), f)

    def test_json_invalide(self):
        with self.assertRaises(ValueError):
            Film.from_json("pas du json")

    def test_json_pas_un_objet(self):
        for texte in ("[]", "42", "null", '"texte"'):
            with self.subTest(texte=texte):
                with self.assertRaises(ValueError):
                    Film.from_json(texte)

    def test_champ_manquant_ou_en_trop(self):
        with self.assertRaises(ValueError):
            Film.from_json('{"titre": "A", "realisateur": "B", "annee": 2000}')
        with self.assertRaises(ValueError):
            Film.from_json('{"titre": "A", "realisateur": "B", "annee": 2000, '
                           '"note": 5, "extra": 1}')

    def test_valeur_invalide_dans_json(self):
        with self.assertRaises(ValueError):
            Film.from_json('{"titre": "A", "realisateur": "B", "annee": 2000, "note": 11}')
        with self.assertRaises(TypeError):
            Film.from_json('{"titre": "A", "realisateur": "B", "annee": "2000", "note": 5}')

    def test_argument_non_chaine(self):
        with self.assertRaises(TypeError):
            Film.from_json(None)
        with self.assertRaises(TypeError):
            Film.from_json(123)


class TestFavoris(unittest.TestCase):
    def setUp(self):
        self.a = film_valide(titre="A", note=9.0)
        self.b = film_valide(titre="B", note=6.0)

    def test_ajouter_et_taille(self):
        fav = Favoris()
        fav.ajouter(self.a)
        fav.ajouter(self.b)
        self.assertEqual(len(fav), 2)
        self.assertIn(self.a, fav)

    def test_ajout_type_invalide(self):
        with self.assertRaises(TypeError):
            Favoris().ajouter("pas un film")

    def test_doublon_refuse(self):
        fav = Favoris([self.a])
        with self.assertRaises(ValueError):
            fav.ajouter(self.a)

    def test_retirer(self):
        fav = Favoris([self.a, self.b])
        fav.retirer(self.a)
        self.assertNotIn(self.a, fav)
        with self.assertRaises(ValueError):
            fav.retirer(self.a)

    def test_trier_ne_modifie_pas_la_liste(self):
        fav = Favoris([self.a, self.b])
        self.assertEqual(fav.trier(), [self.b, self.a])
        self.assertEqual(list(fav), [self.a, self.b])

    def test_aller_retour_json(self):
        fav = Favoris([self.a, self.b])
        copie = Favoris.from_json(fav.to_json())
        self.assertEqual(list(copie), list(fav))

    def test_liste_vide(self):
        self.assertEqual(Favoris().to_json(), "[]")
        self.assertEqual(len(Favoris.from_json("[]")), 0)

    def test_json_invalide(self):
        with self.assertRaises(ValueError):
            Favoris.from_json('{"titre": "A"}')   # objet au lieu d'une liste
        with self.assertRaises(ValueError):
            Favoris.from_json("[1, 2]")            # éléments qui ne sont pas des films
        with self.assertRaises(TypeError):
            Favoris.from_json(None)


if __name__ == "__main__":
    unittest.main()