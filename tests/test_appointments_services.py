import unittest
from datetime import datetime, time, timezone
from types import SimpleNamespace
from unittest.mock import patch
from uuid import uuid4

from fastapi import HTTPException
from pydantic import ValidationError

from app.modules.appointments import services
from app.modules.auth.schemas import RegisterOrganizationData
from app.modules.notifications.schemas import WhatsAppIntegrationInput
from app.modules.patients.schemas import PatientInput


class AppointmentServiceTests(unittest.TestCase):
    def setUp(self):
        self.db = object()
        self.clinic_id = uuid4()
        self.patient_id = uuid4()
        self.dentist_id = uuid4()
        self.procedure_id = uuid4()
        self.start_at = datetime(2026, 1, 5, 9, 0, tzinfo=timezone.utc)
        self.end_at = datetime(2026, 1, 5, 9, 30, tzinfo=timezone.utc)

    def _valid_schedule_mocks(self):
        mocks = [
            patch.object(services, "get_active_patient", return_value=object()),
            patch.object(services, "get_active_dentist", return_value=object()),
            patch.object(
                services,
                "get_active_procedure",
                return_value=SimpleNamespace(duration_minutes=30),
            ),
            patch.object(
                services,
                "get_clinic",
                return_value=SimpleNamespace(timezone="UTC"),
            ),
            patch.object(services, "find_availability", return_value=object()),
            patch.object(services, "find_overlapping_block", return_value=None),
        ]
        return [mock.start() for mock in mocks], mocks

    def test_schedule_accepts_available_slot_with_matching_duration(self):
        mocks, patchers = self._valid_schedule_mocks()
        try:
            services._validate_schedule(
                self.db,
                self.clinic_id,
                self.patient_id,
                self.dentist_id,
                self.procedure_id,
                self.start_at,
                self.end_at,
            )
            mocks[4].assert_called_once_with(
                self.db,
                self.dentist_id,
                1,
                time(9, 0),
                time(9, 30),
            )
        finally:
            for patcher in reversed(patchers):
                patcher.stop()

    def test_schedule_must_match_procedure_duration(self):
        with patch.object(services, "get_active_patient", return_value=object()), patch.object(
            services, "get_active_dentist", return_value=object()
        ), patch.object(
            services,
            "get_active_procedure",
            return_value=SimpleNamespace(duration_minutes=40),
        ):
            with self.assertRaises(HTTPException) as raised:
                services._validate_schedule(
                    self.db,
                    self.clinic_id,
                    self.patient_id,
                    self.dentist_id,
                    self.procedure_id,
                    self.start_at,
                    self.end_at,
                )

        self.assertEqual(raised.exception.status_code, 422)

    def test_schedule_rejects_dentist_block_overlap(self):
        mocks, patchers = self._valid_schedule_mocks()
        try:
            mocks[-1].return_value = object()
            with self.assertRaises(HTTPException) as raised:
                services._validate_schedule(
                    self.db,
                    self.clinic_id,
                    self.patient_id,
                    self.dentist_id,
                    self.procedure_id,
                    self.start_at,
                    self.end_at,
                )
        finally:
            for patcher in reversed(patchers):
                patcher.stop()

        self.assertEqual(raised.exception.status_code, 409)

    def test_schedule_rejects_naive_datetimes(self):
        with self.assertRaises(HTTPException) as raised:
            services._validate_schedule(
                self.db,
                self.clinic_id,
                self.patient_id,
                self.dentist_id,
                self.procedure_id,
                self.start_at.replace(tzinfo=None),
                self.end_at,
            )

        self.assertEqual(raised.exception.status_code, 422)


class DataSchemaTests(unittest.TestCase):
    def test_patient_cpf_is_optional(self):
        self.assertIsNone(PatientInput(name="Paciente").cpf)

    def test_whatsapp_credentials_require_a_vault_reference(self):
        with self.assertRaises(ValidationError):
            WhatsAppIntegrationInput(
                provider="provider",
                credentials_reference="plain-token",
            )

        integration = WhatsAppIntegrationInput(
            provider="provider",
            credentials_reference="secret://clinic-whatsapp",
        )
        self.assertEqual(integration.credentials_reference, "secret://clinic-whatsapp")

    def test_registration_plan_can_be_omitted_or_empty(self):
        registration = RegisterOrganizationData(
            clinic_name="Clínica",
            cidade="São Paulo",
        )
        empty_plan = RegisterOrganizationData(
            clinic_name="Clínica",
            cidade="São Paulo",
            plano={},
        )

        self.assertIsNone(registration.plano)
        self.assertIsNone(empty_plan.plano)
