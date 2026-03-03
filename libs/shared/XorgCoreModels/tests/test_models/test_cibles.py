"""Tests pour le modele Cibles."""

from pydantic import ValidationError

from xorg_core_models.enums import ModeCiblage, ModaliteType
from xorg_core_models.models.cibles import Cibles


class TestCibles:
    def test_creation_minimale(self):
        """Seul le champ mode est requis."""
        cibles = Cibles(mode=ModeCiblage.BROADCAST)

        assert cibles.mode is ModeCiblage.BROADCAST
        assert cibles.clients_ids is None
        assert cibles.plages_ip is None
        assert cibles.lieu_id is None
        assert cibles.modalites_cibles is None
        assert cibles.exclure is None

    def test_creation_complete(self):
        """Creation avec tous les champs remplis."""
        cibles = Cibles(
            mode=ModeCiblage.LISTE,
            clients_ids=["client-1", "client-2"],
            plages_ip=["192.168.1.0/24"],
            lieu_id="bureau-01",
            modalites_cibles=[ModaliteType.AUDIO, ModaliteType.KEYBOARD],
            exclure=["client-3"],
        )

        assert cibles.mode is ModeCiblage.LISTE
        assert cibles.clients_ids == ["client-1", "client-2"]
        assert cibles.plages_ip == ["192.168.1.0/24"]
        assert cibles.lieu_id == "bureau-01"
        assert cibles.modalites_cibles == [
            ModaliteType.AUDIO,
            ModaliteType.KEYBOARD,
        ]
        assert cibles.exclure == ["client-3"]

    def test_defaults(self):
        """Les champs optionnels valent None par defaut."""
        cibles = Cibles(mode=ModeCiblage.MEME_HOST)

        assert cibles.clients_ids is None
        assert cibles.plages_ip is None
        assert cibles.lieu_id is None
        assert cibles.modalites_cibles is None
        assert cibles.exclure is None

    def test_serialisation_json(self):
        """Aller-retour JSON preserve les donnees."""
        cibles = Cibles(
            mode=ModeCiblage.LIEU,
            clients_ids=["c1"],
            plages_ip=["10.0.0.0/8"],
            lieu_id="salle-reunion",
            modalites_cibles=[ModaliteType.AUDIO],
            exclure=["c2"],
        )

        json_str = cibles.model_dump_json()
        restaure = Cibles.model_validate_json(json_str)

        assert restaure.mode is ModeCiblage.LIEU
        assert restaure.clients_ids == ["c1"]
        assert restaure.plages_ip == ["10.0.0.0/8"]
        assert restaure.lieu_id == "salle-reunion"
        assert restaure.modalites_cibles == [ModaliteType.AUDIO]
        assert restaure.exclure == ["c2"]

    def test_tous_les_modes(self):
        """Chaque mode de ciblage est accepte."""
        for mode in ModeCiblage:
            cibles = Cibles(mode=mode)
            assert cibles.mode is mode

    def test_strip_whitespace(self):
        """Les espaces autour des chaines sont supprimes."""
        cibles = Cibles(
            mode=ModeCiblage.LISTE,
            clients_ids=["  client-1  "],
            lieu_id="  bureau  ",
        )

        assert cibles.clients_ids == ["client-1"]
        assert cibles.lieu_id == "bureau"

    def test_strict_mode_rejette_string_pour_enum(self):
        """strict=True empeche de passer une string brute pour mode."""
        try:
            Cibles(mode="BROADCAST")  # type: ignore[arg-type]
            assert False, "Devrait lever ValidationError"
        except ValidationError:
            pass

    def test_strict_mode_rejette_string_dans_liste_enum(self):
        """strict=True empeche de passer des strings dans modalites_cibles."""
        try:
            Cibles(
                mode=ModeCiblage.BROADCAST,
                modalites_cibles=["AUDIO"],  # type: ignore[list-item]
            )
            assert False, "Devrait lever ValidationError"
        except ValidationError:
            pass
