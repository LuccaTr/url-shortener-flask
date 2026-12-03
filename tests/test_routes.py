def create(client, url="https://example.com", alias=None):
    return client.post("/api/links", json={"url": url, "alias": alias})


def test_create_and_redirect(client):
    r = create(client)
    assert r.status_code == 201
    code = r.get_json()["code"]
    assert len(code) == 6

    r = client.get(f"/{code}")
    assert r.status_code == 302
    assert r.headers["Location"] == "https://example.com"


def test_clicks_are_counted(client):
    create(client, alias="docs")
    for _ in range(3):
        client.get("/docs")
    assert client.get("/api/links/docs").get_json()["clicks"] == 3
    assert b"3" in client.get("/stats/docs").data


def test_custom_alias_conflict(client):
    assert create(client, alias="promo").status_code == 201
    r = create(client, alias="promo")
    assert r.status_code == 400
    assert "taken" in r.get_json()["error"]


def test_invalid_input(client):
    assert create(client, url="nope").status_code == 400
    assert create(client, alias="a").status_code == 400
    assert create(client, alias="stats").status_code == 400


def test_unknown_code_404(client):
    assert client.get("/doesnotexist").status_code == 404
    assert client.get("/stats/doesnotexist").status_code == 404
    assert client.get("/api/links/doesnotexist").status_code == 404


def test_html_form(client):
    r = client.post("/", data={"url": "python.org", "alias": "pyorg"})
    assert r.status_code == 200
    assert b"/pyorg" in r.data
    r = client.post("/", data={"url": "invalid"})
    assert "valid URL" in r.get_data(as_text=True)
