"""Module de la classe Quoridor

Classes:
    * Quoridor - Classe pour encapsuler le jeu Quoridor.
    * interpréter_la_ligne_de_commande - Génère un interpréteur de commande.
"""

import argparse
from copy import deepcopy

from quoridor_error import QuoridorError

from graphe import construire_graphe


class Quoridor:
    """Classe pour encapsuler le jeu Quoridor.

    Vous ne devez pas créer d'autre attributs pour votre classe.

    Attributes:
        joueurs (List): Un itérable de deux dictionnaires joueurs
            dont le premier est toujours celui qui débute la partie.
        murs (Dict): Un dictionnaire contenant une clé 'horizontaux' associée à
            la liste des positions [x, y] des murs horizontaux, et une clé 'verticaux'
            associée à la liste des positions [x, y] des murs verticaux.
        tour (int): Un entier positif représentant le tour du jeu (1 pour le premier tour).
    """

    def __init__(self, joueurs, murs=None, tour=1):
        """Constructeur de la classe Quoridor.

        Initialise une partie de Quoridor avec les joueurs, les murs et le tour spécifiés,
        en s'assurant de faire une copie profonde de tout ce qui a besoin d'être copié.

        Cette méthode ne devrait pas être modifiée.
        """
        self.tour = tour
        self.joueurs = deepcopy(joueurs)
        self.murs = deepcopy(murs or {"horizontaux": [], "verticaux": []})

    def état_partie(self):
        """Produire l'état actuel du jeu."""
        return deepcopy({
            "tour": self.tour,
            "joueurs": self.joueurs,
            "murs": self.murs,
        })

    def formater_entête(self):
        """Formater la représentation graphique de la légende."""
        lignes = ["Légende:"]
        for i, joueur in enumerate(self.joueurs, start=1):
            murs_restants = '|' * joueur["murs"]
            lignes.append(f" {i}={joueur['nom']}, murs={murs_restants}")
        return "\n".join(lignes)


    def formater_le_damier(self):
        """Formater la représentation graphique du damier."""
        damier = [['.' for _ in range(9)] for _ in range(9)]
        for i, joueur in enumerate(self.joueurs, start=1):
            x, y = joueur["position"]
            damier[9 - y][x - 1] = str(i)

        lignes = []
        for y in range(9):
            ligne = f"{9 - y} |" + "".join(f"{c} " for c in damier[y]) + '|'
            lignes.append(ligne)
            if y < 8:
                ligne_mur = "  |"
                for x in range(1, 10):
                    if [x, 9 - y] in self.murs['horizontaux']:
                        ligne_mur += "--"
                    else:
                        ligne_mur += "  "
                ligne_mur += '|'
                lignes.append(ligne_mur)

        lignes.append("  +" + "--" * 9 + '+')
        ligne_chiffres = "   " + " ".join(str(i) for i in range(1, 10))
        lignes.append(ligne_chiffres)

        return "\n".join(lignes)

    def __str__(self):
        """Représentation en art ascii de l'état actuel de la partie."""
        entete = self.formater_entête()
        damier = self.formater_le_damier()
        return f"{entete}
{damier}"

    def déplacer_un_joueur(self, joueur, position):
        """Déplace un jeton."""
        j = next((j for j in self.joueurs if j["nom"] == joueur), None)
        if j is None:
            raise QuoridorError("Le joueur n'existe pas.")

        x, y = position
        if not (1 <= x <= 9 and 1 <= y <= 9):
            raise QuoridorError("Position en dehors du damier.")

        j["position"] = [x, y]

    def placer_un_mur(self, joueur, position, orientation):
        """Placer un mur."""
        j = next((j for j in self.joueurs if j["nom"] == joueur), None)
        if j is None:
            raise QuoridorError("Le joueur n'existe pas.")

        if j["murs"] == 0:
            raise QuoridorError("Le joueur a déjà placé tous ses murs.")

        x, y = position
        if not (1 <= x <= 8 and 1 <= y <= 8):
            raise QuoridorError("Position invalide.")

        if orientation == 'H':
            if [x, y] in self.murs["horizontaux"]:
                raise QuoridorError("Un mur occupe déjà cette position.")
            self.murs["horizontaux"].append([x, y])
        elif orientation == 'V':
            if [x, y] in self.murs["verticaux"]:
                raise QuoridorError("Un mur occupe déjà cette position.")
            self.murs["verticaux"].append([x, y])
        else:
            raise QuoridorError("Orientation invalide.")

        j["murs"] -= 1

    def appliquer_un_coup(self, joueur, coup, position):
        """Appliquer un coup."""
        if coup == "D":
            self.déplacer_un_joueur(joueur, position)
        elif coup in ("MH", "MV"):
            orientation = "H" if coup == "MH" else "V"
            self.placer_un_mur(joueur, position, orientation)
        else:
            raise QuoridorError("Type de coup invalide.")

        if joueur == self.joueurs[1]["nom"]:
            self.tour += 1

    def sélectionner_un_coup(self, joueur):
        """Récupérer le coup."""
        coup = input("Quel coup voulez-vous jouer ? ('D', 'MH', 'MV') : ").strip()
        position_str = input("Donnez la position du coup à jouer ('x, y') : ").strip()
        try:
            x_str, y_str = position_str.split(",")
            position = [int(x_str), int(y_str)]
        except Exception:
            raise QuoridorError("Position invalide.")
        return coup, position

    def partie_terminée(self):
        """Déterminer si la partie est terminée."""
        for joueur in self.joueurs:
            if joueur["position"][1] == 9:
                return joueur["nom"] if self.joueurs.index(joueur) == 0 else self.joueurs[1]["nom"]
            if joueur["position"][1] == 1:
                return joueur["nom"] if self.joueurs.index(joueur) == 1 else self.joueurs[0]["nom"]
        return False

    def jouer_un_coup(self, joueur):
        """Jouer un coup automatique pour un joueur."""
        if self.partie_terminée():
            raise QuoridorError("La partie est déjà terminée.")

        coup, position = self.sélectionner_un_coup(joueur)
        self.appliquer_un_coup(joueur, coup, position)
        return coup, position


def interpréter_la_ligne_de_commande():
    """Génère un interpréteur de commande."""
    parser = argparse.ArgumentParser()
    parser.add_argument("idul", help="IDUL du joueur")
    return parser.parse_args()
