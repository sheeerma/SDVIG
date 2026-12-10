import json

from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_GET, require_http_methods

from .forms import ArticleForm
from .models import Article


@require_GET
def index(request):
    query = request.GET.get("q", "").strip()
    articles = Article.objects.all()
    if query:
        # Для небольшой ленты casefold даёт одинаковый поиск при любой локали БД.
        articles = [a for a in articles if query.casefold() in (a.title + " " + a.content).casefold()]
    return render(request, "articles/list.html", {"articles": articles, "q": query})


@require_GET
def detail(request, pk):
    article = get_object_or_404(Article, pk=pk)
    return render(request, "articles/detail.html", {"article": article})


@require_http_methods(["GET", "POST"])
def editor(request, pk=None):
    # Без instance форма создаёт запись, с instance обновляет выбранную.
    article = get_object_or_404(Article, pk=pk) if pk is not None else None
    form = ArticleForm(request.POST if request.method == "POST" else None, instance=article)
    if request.method == "POST" and form.is_valid():
        saved = form.save()
        messages.success(request, "Изменения сохранены" if article else "Статья опубликована")
        return redirect("articles:detail", pk=saved.pk)
    return render(request, "articles/form.html", {"form": form, "article": article})


def serialize(article):
    return {"id": article.pk, "title": article.title, "content": article.content,
            "created_at": article.created_at.isoformat(), "updated_at": article.updated_at.isoformat()}


def response(data, status=200):
    return JsonResponse(data, status=status, json_dumps_params={"ensure_ascii": False})


def write_json(request, article=None):
    if request.content_type != "application/json":
        return response({"error": "Укажите Content-Type application/json"}, 415)
    try:
        data = json.loads(request.body)
    except (ValueError, UnicodeError):
        return response({"error": "Ошибка синтаксиса JSON"}, 400)
    if not isinstance(data, dict) or not data or any(
        key not in ("title", "content") or not isinstance(value, str)
        for key, value in data.items()
    ):
        return response({"error": "Допустимы только строковые поля title и content"}, 400)
    if request.method == "PATCH":
        data = {"title": article.title, "content": article.content, **data}
    form = ArticleForm(data, instance=article)
    if not form.is_valid():
        return response({"errors": form.errors.get_json_data()}, 400)
    saved = form.save()
    result = response(serialize(saved), 201 if article is None else 200)
    result["Location"] = reverse("articles:resource", args=[saved.pk])
    return result


@ensure_csrf_cookie
@require_http_methods(["GET", "POST"])
def collection(request):
    if request.method == "POST":
        return write_json(request)
    return response({"articles": [serialize(a) for a in Article.objects.all()]})


@ensure_csrf_cookie
@require_http_methods(["GET", "PUT", "PATCH"])
def resource(request, pk):
    article = Article.objects.filter(pk=pk).first()
    if article is None:
        return response({"error": "Статья не найдена"}, 404)
    if request.method == "GET":
        return response(serialize(article))
    return write_json(request, article)
