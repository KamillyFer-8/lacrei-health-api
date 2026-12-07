from uuid import uuid4


class GatewayUnavailable(Exception):
    pass


class AsaasMock:
    def create_payment(self, payload):
        return {
            "id": f"mock_{uuid4().hex}",
            "status": "PENDING",
            "externalReference": payload["externalReference"],
            "value": payload["value"],
            "netValue": payload["value"],
            "split": payload["split"],
            "simulated": True,
        }


def create_appointment_payment(appointment_id, details):
    payload = {
        "customer": "cus_mock_demo",
        "billingType": "UNDEFINED",
        "externalReference": f"appointment:{appointment_id}",
        **details,
        "dueDate": details["dueDate"].isoformat(),
    }
    return AsaasMock().create_payment(payload)
