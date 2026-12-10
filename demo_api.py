"""Проверка локального API без установки дополнительных пакетов."""
import json
from http.cookiejar import CookieJar
from urllib.request import Request, build_opener, HTTPCookieProcessor

base = "http://127.0.0.1:8000/api/articles"
cookies = CookieJar()
client = build_opener(HTTPCookieProcessor(cookies))


def request(method, url, data=None):
    headers = {}
    body = None
    if data is not None:
        headers["Content-Type"] = "application/json"
        headers["X-CSRFToken"] = next(c.value for c in cookies if c.name == "csrftoken")
        body = json.dumps(data).encode()
    with client.open(Request(url, body, headers, method=method), timeout=10) as result:
        value = json.load(result)
        print(method, url, result.status, value.get("title", "Список статей"))
        return value


if __name__ == "__main__":
    request("GET", base)
    article = request("POST", base, {"title":"Проверка API", "content":"Статья из Python"})
    url = f"{base}/{article['id']}"
    request("PATCH", url, {"title":"Статья обновлена через API"})
    print(request("GET", url))
