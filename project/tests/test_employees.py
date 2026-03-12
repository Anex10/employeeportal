
import uuid
import pytest
from decimal import Decimal


def _employee_payload():
    suffix = uuid.uuid4().hex[:8]
    return {
        "name": f"Alice {suffix}",
        "email": f"alice.{suffix}@example.com",
        "department": "Engineering",
        "salary": "75000.00", 
    }


@pytest.mark.asyncio
async def test_get_all_employees_list(client):
    res = await client.get("/employees/")
    assert res.status_code == 200, f"GET /employees/ failed: {res.status_code} {res.text}"
    data = res.json()
    assert isinstance(data, list), f"Expected list, got {type(data).__name__}"


@pytest.mark.asyncio
async def test_employees_crud_flow(client):
    payload = _employee_payload()
    res = await client.post("/employees/", json=payload)
    assert res.status_code == 201, f"Create failed: {res.status_code} {res.text}"
    created = res.json()

    emp_id = created.get("id")
    assert isinstance(emp_id, int)
    assert created.get("name") == payload["name"]
    assert created.get("email") == payload["email"]
    assert created.get("department") == payload["department"]
    assert Decimal(str(created.get("salary"))) == Decimal(payload["salary"])

    res = await client.get(f"/employees/{emp_id}")
    assert res.status_code == 200, f"GET /employees/{emp_id} failed: {res.status_code} {res.text}"
    fetched = res.json()
    assert fetched["id"] == emp_id
    assert fetched["email"] == payload["email"]
    assert Decimal(str(fetched["salary"])) == Decimal(payload["salary"])

    update_body = {"department": "R&D", "salary": "80000.50"}
    res = await client.put(f"/employees/{emp_id}", json=update_body)
    assert res.status_code == 200, f"PUT /employees/{emp_id} failed: {res.status_code} {res.text}"
    updated = res.json()
    assert updated["department"] == "R&D"
    assert Decimal(str(updated["salary"])) == Decimal("80000.50")

    res = await client.delete(f"/employees/{emp_id}")
    assert res.status_code == 204, f"DELETE /employees/{emp_id} expected 204, got {res.status_code}: {res.text}"

    res = await client.get(f"/employees/{emp_id}")
    assert res.status_code == 404


@pytest.mark.asyncio
async def test_employees_create_conflict_on_email(client):
    first = _employee_payload()
    res = await client.post("/employees/", json=first)
    assert res.status_code == 201, f"Initial create failed: {res.status_code} {res.text}"

    dup = _employee_payload()
    dup["email"] = first["email"]
    res = await client.post("/employees/", json=dup)
    assert res.status_code == 400
    assert res.json().get("detail") == "Employee with this email or name already exists"


@pytest.mark.asyncio
async def test_employees_update_empty_body(client):
    payload = _employee_payload()
    res = await client.post("/employees/", json=payload)
    assert res.status_code == 201, f"Create failed: {res.status_code} {res.text}"
    emp_id = res.json()["id"]

    res = await client.put(f"/employees/{emp_id}", json={})
    assert res.status_code == 400
    assert res.json().get("detail") == "No fields provided to update"