import io
from pathlib import Path

import yaml
from PIL import Image

from event_preisliste import create_app


def app(tmp_path):
    return create_app({"TESTING": True, "DATA_DIR": tmp_path, "ADMIN_PASSWORD": "test-passwort"})


def login(client):
    return client.post("/admin/login", data={"password": "test-passwort"})


def test_health_and_empty_home(tmp_path):
    client = app(tmp_path).test_client()
    assert client.get("/health").json["ok"] is True
    assert "keine Veranstaltung" in client.get("/").get_data(as_text=True)


def test_admin_event_item_and_qr_flow(tmp_path):
    client = app(tmp_path).test_client()
    assert client.get("/admin").status_code == 401
    assert login(client).status_code == 302
    response = client.post("/admin/events", data={
        "title": "Adventmarkt", "slug": "adventmarkt", "subtitle": "Punsch und Essen",
        "date_text": "28. November", "location": "Dorfplatz", "accent": "#8b1e3f",
    })
    assert response.status_code == 302
    response = client.post("/admin/events/1/items", data={
        "category": "Getränke", "name": "Kinderpunsch", "description": "0,25 Liter", "price": "3,50",
    })
    assert response.status_code == 302
    assert client.get("/e/adventmarkt").status_code == 404
    client.post("/admin/events/1/toggle")
    page = client.get("/e/adventmarkt")
    assert page.status_code == 200
    assert "Kinderpunsch" in page.get_data(as_text=True)
    qr = client.get("/e/adventmarkt/qr.png")
    assert qr.status_code == 200
    assert qr.mimetype == "image/png"


def test_rejects_invalid_slug_and_cross_origin(tmp_path):
    client = app(tmp_path).test_client()
    login(client)
    client.post("/admin/events", data={"title": "Test", "slug": "Nicht gültig"})
    assert "Noch keine Veranstaltung" in client.get("/admin").get_data(as_text=True)
    response = client.post("/admin/events", headers={"Origin": "https://evil.example"}, data={"title": "Test", "slug": "test"})
    assert response.status_code == 403


def test_interactive_map_upload_and_marker(tmp_path):
    client = app(tmp_path).test_client()
    login(client)
    client.post("/admin/events", data={"title": "Feuerwehrfest", "slug": "feuerwehrfest"})
    image_data = io.BytesIO()
    Image.new("RGB", (40, 20), "white").save(image_data, format="PNG")
    image_data.seek(0)
    response = client.post("/admin/events/1/map", data={"map": (image_data, "plan.png")}, content_type="multipart/form-data")
    assert response.status_code == 302
    response = client.post("/admin/events/1/markers", data={
        "label": "Getränkestand", "description": "Punsch und Saft", "kind": "getraenk", "x": "25.5", "y": "70.25",
    })
    assert response.status_code == 302
    client.post("/admin/events/1/toggle")
    page = client.get("/e/feuerwehrfest")
    assert "Interaktiver Plan" in page.get_data(as_text=True)
    assert "Getränkestand" in page.get_data(as_text=True)
    assert client.get("/e/feuerwehrfest/map").status_code == 200


def test_admin_can_edit_event_and_mark_item_sold_out(tmp_path):
    client = app(tmp_path).test_client()
    login(client)
    client.post("/admin/events", data={"title": "Markt", "slug": "markt"})
    client.post("/admin/events/1/update", data={
        "title": "Adventmarkt", "subtitle": "Am Dorfplatz", "date_text": "1. Dezember",
        "location": "Dorfplatz", "opening_hours": "10–20 Uhr", "accent": "#225544",
    })
    client.post("/admin/events/1/items", data={"category": "Essen", "name": "Kekse", "price": "2.00"})
    response = client.post("/admin/events/1/items/1/update", data={
        "category": "Essen", "name": "Weihnachtskekse", "description": "Hausgemacht", "price": "2,50",
        "labels": "vegetarisch", "allergens": "A, C", "sort_order": "1", "sold_out": "1",
    })
    assert response.status_code == 302
    client.post("/admin/events/1/toggle")
    page = client.get("/e/markt").get_data(as_text=True)
    assert "Adventmarkt" in page
    assert "10–20 Uhr" in page
    assert "Weihnachtskekse" in page
    assert "Ausverkauft" in page
    assert "vegetarisch" in page
    assert "Allergene: A, C" in page


def test_casaos_manifest_is_installable():
    manifest = yaml.safe_load(Path("Apps/EventPreisliste/docker-compose.yml").read_text())
    service = manifest["services"]["event-preisliste"]
    assert service["image"] == "ghcr.io/thoms263/event-preisliste:1.3.0"
    assert service["pull_policy"] == "always"
    assert service["ports"][0]["published"] == "8090"
    compose = yaml.safe_load(Path("compose.yaml").read_text())
    assert compose["services"]["event-preisliste"]["ports"] == ["8090:8080"]
    assert service["volumes"][0]["target"] == "/data"
    assert manifest["x-casaos"]["main"] == "event-preisliste"


def test_clone_csv_backup_and_pwa(tmp_path):
    client = app(tmp_path).test_client()
    login(client)
    client.post("/admin/events", data={"title": "Markt", "slug": "markt"})
    client.post("/admin/events/1/items", data={"category": "Getränke", "name": "Punsch", "price": "4.50"})
    assert client.post("/admin/events/1/clone", data={"slug": "markt-2027"}).status_code == 302
    exported = client.get("/admin/events/1/items.csv")
    assert exported.status_code == 200 and "Punsch" in exported.get_data(as_text=True)
    backup = client.get("/admin/backup.zip")
    assert backup.status_code == 200 and backup.data.startswith(b"PK")
    assert client.get("/manifest.webmanifest").status_code == 200
    worker = client.get("/service-worker.js").get_data(as_text=True)
    assert "event-preisliste-v7" in worker and "request.mode==='navigate'" in worker
    restored = client.post("/admin/backup/restore", data={"backup": (io.BytesIO(backup.data), "backup.zip")}, content_type="multipart/form-data")
    assert restored.status_code == 302


def test_cash_mode_schedule_complete_csv_and_print_view(tmp_path):
    client = app(tmp_path).test_client()
    login(client)
    client.post("/admin/events", data={"title": "Fest", "slug": "fest"})
    client.post("/admin/events/1/stands", data={"name": "Bar", "kind": "getraenk"})
    client.post("/admin/events/1/items", data={
        "stand_id": "1", "category": "Getränke", "name": "Saft", "price": "2.50",
        "available_from": "2026-01-01T10:00", "available_until": "2027-01-01T22:00",
    })
    client.post("/admin/events/1/toggle")
    page = client.get("/e/fest").get_data(as_text=True)
    assert "Kassenmodus" in page and 'data-item-price="250"' in page and "Keine Zahlung" in page
    csv_text = client.get("/admin/events/1/items.csv").get_data(as_text=True)
    assert "Sichtbar ab" in csv_text and "2026-01-01T10:00" in csv_text
    printable = client.get("/admin/events/1/print").get_data(as_text=True)
    assert "Drucken / PDF speichern" in printable and "Saft" in printable and "qr.png" in printable


def test_password_change_and_login_rate_limit(tmp_path):
    client = app(tmp_path).test_client()
    login(client)
    assert client.post("/admin/password", data={"password": "neues-sehr-langes-passwort"}).status_code == 302
    assert client.post("/admin/login", data={"password": "neues-sehr-langes-passwort"}).status_code == 302
    other = app(tmp_path / "other").test_client()
    for _ in range(10):
        other.post("/admin/login", data={"password": "falsch"})
    assert other.post("/admin/login", data={"password": "falsch"}).status_code == 429


def test_first_run_setup(tmp_path, monkeypatch):
    monkeypatch.delenv("EVENT_ADMIN_PASSWORD", raising=False)
    first_run = create_app({"TESTING": True, "DATA_DIR": tmp_path})
    client = first_run.test_client()
    assert client.get("/admin/login").location.endswith("/admin/setup")
    assert client.post("/admin/setup", data={"password": "zu-kurz", "confirmation": "zu-kurz"}).status_code == 200
    response = client.post("/admin/setup", data={
        "password": "sicheres-passwort-2026", "confirmation": "sicheres-passwort-2026",
    })
    assert response.location.endswith("/admin")
    assert (tmp_path / ".admin-password-hash").is_file()


def test_read_only_home_assistant_status_token(tmp_path):
    client = app(tmp_path).test_client()
    token = (tmp_path / ".home-assistant-status-token").read_text().strip()
    assert client.get("/api/status").status_code == 401
    assert client.get("/api/status", headers={"Authorization": "Bearer wrong"}).status_code == 401
    response = client.get("/api/status", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    assert response.json["version"] == "1.3.0"
    login(client)
    assert client.post("/admin/status-token/rotate").status_code == 302
    replacement = (tmp_path / ".home-assistant-status-token").read_text().strip()
    assert replacement != token
    assert client.get("/api/status", headers={"Authorization": f"Bearer {token}"}).status_code == 401
    assert client.get("/api/status", headers={"Authorization": f"Bearer {replacement}"}).status_code == 200


def test_security_headers_and_public_url_validation(tmp_path, monkeypatch):
    client = app(tmp_path).test_client()
    assert client.post(
        "/admin/login",
        headers={"Sec-Fetch-Site": "cross-site"},
        data={"password": "test-passwort"},
    ).status_code == 403
    response = client.post(
        "/admin/login",
        headers={"X-Forwarded-Proto": "https"},
        data={"password": "test-passwort"},
    )
    assert response.headers["Cache-Control"] == "private, no-store"
    assert response.headers["Strict-Transport-Security"].startswith("max-age=")
    assert "Secure" in response.headers.get("Set-Cookie", "")
    monkeypatch.setenv("EVENT_PUBLIC_URL", "https://example.org/unsafe")
    try:
        create_app({"TESTING": True, "DATA_DIR": tmp_path / "invalid"})
    except ValueError:
        pass
    else:
        raise AssertionError("An EVENT_PUBLIC_URL with a path must be rejected")


def test_operator_is_limited_to_assigned_stand_and_price_history(tmp_path):
    client = app(tmp_path).test_client()
    login(client)
    client.post("/admin/events", data={"title": "Markt", "slug": "markt"})
    client.post("/admin/events/1/stands", data={"name": "Punsch", "kind": "getraenk"})
    client.post("/admin/events/1/stands", data={"name": "Kekse", "kind": "essen"})
    client.post("/admin/events/1/items", data={"stand_id": "1", "name": "Tee", "price": "2.50"})
    client.post("/admin/events/1/items", data={"stand_id": "2", "name": "Keks", "price": "1.50"})
    client.post("/admin/operators", data={
        "username": "punschstand", "password": "sicheres-startpasswort", "stand_id": "1",
    })
    client.post("/admin/logout")
    response = client.post("/admin/login", data={
        "username": "punschstand", "password": "sicheres-startpasswort",
    })
    assert response.location.endswith("/operator")
    page = client.get("/operator").get_data(as_text=True)
    assert "Tee" in page and "Keks" not in page
    assert client.post("/operator/items/1", data={"price": "3.00", "sold_out": "1"}).status_code == 302
    assert client.post("/operator/items/2", data={"price": "9.00"}).status_code == 404
    assert client.get("/admin").status_code == 401
    client.post("/admin/logout")
    login(client)
    assert "operator:punschstand" in client.get("/admin/events/1").get_data(as_text=True)


def test_item_image_and_privacy_preserving_visitor_stats(tmp_path):
    client = app(tmp_path).test_client()
    login(client)
    client.post("/admin/events", data={"title": "Markt", "slug": "markt"})
    client.post("/admin/events/1/items", data={"name": "Punsch", "price": "4.00"})
    image_data = io.BytesIO()
    Image.new("RGB", (40, 30), "red").save(image_data, format="PNG")
    image_data.seek(0)
    assert client.post("/admin/events/1/items/1/image", data={
        "image": (image_data, "punsch.png"),
    }, content_type="multipart/form-data").status_code == 302
    client.post("/admin/events/1/toggle")
    client.post("/admin/logout")
    assert client.get("/e/markt").status_code == 200
    assert client.get("/e/markt").status_code == 200
    assert client.get("/e/markt/items/1/image").mimetype == "image/webp"
    login(client)
    assert "1 Besuche" in client.get("/admin/events/1").get_data(as_text=True)


def test_stands_can_be_selected_and_items_assigned(tmp_path):
    client = app(tmp_path).test_client()
    login(client)
    client.post("/admin/events", data={"title": "Adventmarkt", "slug": "adventmarkt"})
    client.post("/admin/events/1/stands", data={
        "name": "Punschstand", "description": "Heiße Getränke", "kind": "getraenk",
        "accent": "#8b1e3f", "sort_order": "1",
    })
    client.post("/admin/events/1/stands", data={
        "name": "Kekshütte", "description": "Hausgemachte Kekse", "kind": "essen",
        "accent": "#225544", "sort_order": "2",
    })
    client.post("/admin/events/1/items", data={
        "stand_id": "1", "category": "Getränke", "name": "Kinderpunsch", "name_en": "Children's punch",
        "description_en": "Alcohol-free", "price": "3,50",
    })
    client.post("/admin/events/1/items", data={
        "stand_id": "2", "category": "Essen", "name": "Vanillekipferl", "price": "2,00",
    })
    client.post("/admin/events/1/toggle")
    page = client.get("/e/adventmarkt").get_data(as_text=True)
    assert "Welchen Stand möchtest du sehen?" in page
    assert 'data-stand="1"' in page and "Kinderpunsch" in page
    assert 'data-stand="2"' in page and "Vanillekipferl" in page
    response = client.post("/admin/events/1/stands/1/update", data={
        "name": "Punschstand", "name_en": "Mulled wine stall", "description": "Heiße Getränke",
        "description_en": "Hot drinks", "kind": "getraenk", "accent": "#8b1e3f", "sort_order": "1",
        "opening_hours": "Sa 14–22 Uhr", "contact": "feuerwehr@example.org", "status": "open", "active": "1",
    })
    assert response.status_code == 302
    english = client.get("/e/adventmarkt?lang=en&stand=1").get_data(as_text=True)
    assert "Mulled wine stall" in english and "Children&#39;s punch" in english and "Hot drinks" in english
    image_data = io.BytesIO()
    Image.new("RGB", (30, 20), "orange").save(image_data, format="JPEG")
    image_data.seek(0)
    assert client.post("/admin/events/1/stands/1/image", data={"image": (image_data, "stand.jpg")}, content_type="multipart/form-data").status_code == 302
    assert client.get("/e/adventmarkt/stands/1/image").status_code == 200
    assert client.get("/e/adventmarkt/stands/1/qr.png").mimetype == "image/png"
    assert "Scannen und Angebot ansehen" in client.get("/admin/events/1/stands/1/sign").get_data(as_text=True)
    assert client.post("/admin/events/1/stands/reorder", json={"order": [2, 1]}).json["ok"] is True
    client.post("/admin/events/1/stands/2/update", data={
        "name": "Kekshütte", "kind": "essen", "accent": "#225544", "sort_order": "2",
    })
    page = client.get("/e/adventmarkt").get_data(as_text=True)
    assert "Kinderpunsch" in page and "Vanillekipferl" not in page
    exported = client.get("/admin/events/1/items.csv").get_data(as_text=True)
    assert "Stand;Kategorie" in exported and "Punschstand" in exported
