from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import TransactionTestCase


class OwnerMigrationTests(TransactionTestCase):
    def test_legacy_rows_and_relationship_survive_without_owner_assignment(self):
        previous = [("appointments", "0001_initial"), ("professionals", "0001_initial")]
        current = [
            ("appointments", "0001_initial"),
            ("professionals", "0002_healthprofessional_owner"),
        ]
        executor = MigrationExecutor(connection)
        self.addCleanup(self.restore_schema)
        executor.migrate(previous)
        historical = executor.loader.project_state(previous).apps

        professional = historical.get_model("professionals", "HealthProfessional").objects.create(
            social_name="Nome legado fictício",
            profession="Enfermagem",
            address="Rua Fictícia",
            contact="legacy@example.test",
        )
        appointment = historical.get_model("appointments", "Appointment").objects.create(
            professional=professional, scheduled_at="2026-12-15T14:00:00Z"
        )
        executor = MigrationExecutor(connection)
        executor.migrate(current)

        migrated = executor.loader.project_state(current).apps
        row = migrated.get_model("professionals", "HealthProfessional").objects.get(
            pk=professional.pk
        )
        linked = migrated.get_model("appointments", "Appointment").objects.get(pk=appointment.pk)
        self.assertEqual(row.social_name, "Nome legado fictício")
        self.assertIsNone(row.owner_id)
        self.assertEqual(linked.professional_id, row.pk)

    @staticmethod
    def restore_schema():
        executor = MigrationExecutor(connection)
        executor.migrate(executor.loader.graph.leaf_nodes())
