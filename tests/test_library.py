def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_add_and_search_book(client):
    response = client.post("/books", json={
        "title": "Abai Zholy",
        "author": "Mukhtar Auezov",
        "year": 1942,
        "copies": 3,
    })
    assert response.status_code == 201
    assert response.json()["available"] == 3

    search = client.get("/books?search=Abai")
    assert search.status_code == 200
    assert len(search.json()) == 1
    assert search.json()[0]["title"] == "Abai Zholy"


def test_reader_and_borrow_return(client):
    book = client.post("/books", json={
        "title": "The Hobbit", "author": "J.R.R. Tolkien",
        "year": 1937, "copies": 1
    }).json()

    reader = client.post("/readers", json={
        "name": "Test Reader", "email": "reader@example.com"
    }).json()

    loan = client.post("/loans", json={
        "book_id": book["id"], "reader_id": reader["id"]
    })
    assert loan.status_code == 201

    unavailable = client.post("/loans", json={
        "book_id": book["id"], "reader_id": reader["id"]
    })
    assert unavailable.status_code == 409

    returned = client.post(f"/loans/{loan.json()['id']}/return")
    assert returned.status_code == 200
