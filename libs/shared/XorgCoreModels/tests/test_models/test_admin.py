"""Tests pour le modele Admin."""

from datetime import datetime, timezone
from uuid import UUID, uuid4

from pydantic import ValidationError

from xorg_core_models.models.admin import Admin


class TestAdmin:
    def test_creation_minimale(self):
        """Seul le champ login est requis."""
        admin = Admin(login="admin01")

        assert isinstance(admin.id, UUID)
        assert admin.login == "admin01"
        assert admin.actif is True
        assert isinstance(admin.date_creation, datetime)

    def test_creation_complete(self):
        """Creation avec tous les champs explicites."""
        uid = uuid4()
        now = datetime.now(timezone.utc)

        admin = Admin(
            id=uid,
            login="superadmin",
            actif=False,
            date_creation=now,
        )

        assert admin.id == uid
        assert admin.login == "superadmin"
        assert admin.actif is False
        assert admin.date_creation == now

    def test_defaults(self):
        """Les valeurs par defaut sont correctes."""
        admin = Admin(login="test")

        assert admin.actif is True
        assert isinstance(admin.id, UUID)
        assert isinstance(admin.date_creation, datetime)
        assert admin.date_creation.tzinfo is not None

    def test_id_unique_par_defaut(self):
        """Deux admins sans id explicite ont des ids differents."""
        admin1 = Admin(login="a")
        admin2 = Admin(login="b")

        assert admin1.id != admin2.id

    def test_date_creation_utc(self):
        """La date de creation par defaut est en UTC."""
        admin = Admin(login="utc_test")

        assert admin.date_creation.tzinfo is not None
        assert admin.date_creation.tzinfo == timezone.utc

    def test_serialisation_json(self):
        """Aller-retour JSON preserve les donnees."""
        uid = uuid4()
        now = datetime.now(timezone.utc)
        admin = Admin(id=uid, login="serde", actif=False, date_creation=now)

        json_str = admin.model_dump_json()
        restaure = Admin.model_validate_json(json_str)

        assert restaure.id == uid
        assert restaure.login == "serde"
        assert restaure.actif is False
        assert restaure.date_creation == now

    def test_strip_whitespace_login(self):
        """Les espaces autour du login sont supprimes."""
        admin = Admin(login="  admin  ")

        assert admin.login == "admin"

    def test_strict_rejette_string_pour_uuid(self):
        """strict=True empeche de passer une string pour l'UUID."""
        try:
            Admin(
                id="12345678-1234-1234-1234-123456789abc",  # type: ignore[arg-type]
                login="test",
            )
            assert False, "Devrait lever ValidationError"
        except ValidationError:
            pass

    def test_strict_rejette_int_pour_bool(self):
        """strict=True empeche de passer 1/0 pour actif."""
        try:
            Admin(login="test", actif=1)  # type: ignore[arg-type]
            assert False, "Devrait lever ValidationError"
        except ValidationError:
            pass

    def test_strict_rejette_string_pour_datetime(self):
        """strict=True empeche de passer une string pour date_creation."""
        try:
            Admin(
                login="test",
                date_creation="2024-01-01T00:00:00Z",  # type: ignore[arg-type]
            )
            assert False, "Devrait lever ValidationError"
        except ValidationError:
            pass
