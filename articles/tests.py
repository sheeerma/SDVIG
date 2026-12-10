from django.test import Client, TestCase
from .models import Article


class Publications(TestCase):
    def setUp(self):
        self.article = Article.objects.create(title="Образец", content="Первая строка")
        self.url = f"/articles/{self.article.pk}"
        self.api = "/api" + self.url

    def test_list(self):
        self.assertContains(self.client.get("/articles"), "Образец")

    def test_search(self):
        self.assertContains(self.client.get("/articles", {"q":"ОБРАЗЕЦ"}), "Первая строка")
        self.assertNotContains(self.client.get("/articles", {"q":"вода"}), "Первая строка")

    def test_create(self):
        data = {"title":"Статья", "content":"Первая публикация"}
        result = self.client.post("/articles/create", data)
        self.assertRedirects(result, f"/articles/{Article.objects.get(**data).pk}")

    def test_edit(self):
        self.assertContains(self.client.get(self.url+"/edit"), "Образец")
        self.client.post(self.url+"/edit", {"title":"Правка", "content":"Текст"})
        self.article.refresh_from_db()
        self.assertEqual(self.article.title, "Правка")
        self.assertEqual(Article.objects.count(), 1)

    def test_invalid(self):
        self.client.post(self.url+"/edit", {"title":"  ", "content":"Текст"})
        self.assertEqual(Article.objects.get().title, "Образец")

    def test_not_found(self):
        for path in ["/articles/999/edit","/articles/999","/api/articles/999"]:
            self.assertEqual(self.client.get(path).status_code, 404)

    def test_api_get(self):
        data = self.client.get("/api/articles").json()["articles"]
        self.assertEqual(data, [self.client.get(self.api).json()])

    def test_api_post(self):
        client = Client(enforce_csrf_checks=True)
        client.get("/api/articles")
        data = {"title":"Заголовок", "content":"Текст"}
        self.assertEqual(client.post("/api/articles",data,content_type="application/json").status_code,403)
        result = client.post("/api/articles",data,content_type="application/json",
                             HTTP_X_CSRFTOKEN=client.cookies["csrftoken"].value)
        self.assertEqual(result.status_code,201)
        self.assertEqual(client.get(result["Location"]).json()["title"],"Заголовок")

    def test_api_update(self):
        r = self.client.patch(self.api, {"title":"Правка"}, content_type="application/json")
        self.assertEqual(r.json()["content"],"Первая строка")
        r = self.client.put(self.api, {"title":"Замена","content":"Новый текст"}, content_type="application/json")
        self.assertEqual(r.json()["content"],"Новый текст")
        self.assertEqual(Article.objects.count(),1)

    def test_api_errors(self):
        for payload in ["{", "[]", '{"title": 7}', '{"content":" "}', '{}']:
            self.assertEqual(self.client.patch(self.api,payload,content_type="application/json").status_code,400)
        self.assertEqual(self.client.post("/api/articles",{}).status_code,415)
        self.assertEqual(self.client.delete(self.api).status_code,405)
