from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from .forms import (
    CategoryForm,
    CompleteRequestForm,
    DesignRequestForm,
    RegistrationForm,
    TakeInProgressForm,
)
from .models import Category, DesignRequest


def index(request):
    completed_requests = DesignRequest.objects.filter(
        status=DesignRequest.STATUS_DONE
    ).select_related("category")[:4]
    in_progress_count = DesignRequest.objects.filter(
        status=DesignRequest.STATUS_IN_PROGRESS
    ).count()
    return render(
        request,
        "main/index.html",
        {
            "completed_requests": completed_requests,
            "in_progress_count": in_progress_count,
        },
    )


def register_view(request):
    if request.method == "POST":
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("profile")
    else:
        form = RegistrationForm()
    return render(request, "main/register.html", {"form": form})


@login_required
def profile_view(request):
    status_filter = request.GET.get("status", "")
    user_requests = DesignRequest.objects.filter(
        user=request.user
    ).select_related("category")

    valid_statuses = {
        DesignRequest.STATUS_NEW,
        DesignRequest.STATUS_IN_PROGRESS,
        DesignRequest.STATUS_DONE,
    }
    if status_filter in valid_statuses:
        user_requests = user_requests.filter(status=status_filter)
    else:
        status_filter = ""

    user_requests = user_requests.order_by("-created_at")

    return render(
        request,
        "main/profile.html",
        {
            "requests": user_requests,
            "status_filter": status_filter,
            "status_choices": DesignRequest.STATUS_CHOICES,
        },
    )


@login_required
def create_request_view(request):
    if request.method == "POST":
        form = DesignRequestForm(request.POST, request.FILES)
        if form.is_valid():
            design_request = form.save(commit=False)
            design_request.user = request.user
            design_request.status = DesignRequest.STATUS_NEW
            design_request.save()
            messages.success(request, "Заявка успешно создана.")
            return redirect("profile")
    else:
        form = DesignRequestForm()
    return render(request, "main/request_create.html", {"form": form})


@login_required
def delete_request_view(request, pk):
    design_request = get_object_or_404(DesignRequest, pk=pk, user=request.user)

    if design_request.status != DesignRequest.STATUS_NEW:
        raise Http404("Удалять можно только заявки в статусе «Новая».")

    if request.method == "POST":
        design_request.delete()
        messages.success(request, "Заявка удалена.")
        return redirect("profile")

    return render(
        request,
        "main/request_confirm_delete.html",
        {"design_request": design_request},
    )


def is_admin(user):
    return user.is_authenticated and (user.is_staff or user.is_superuser)


@user_passes_test(is_admin, login_url="login")
def admin_panel_view(request):
    all_requests = DesignRequest.objects.select_related("category", "user").order_by(
        "-created_at"
    )
    categories = Category.objects.all().order_by("name")
    return render(
        request,
        "main/panelka_admina.html",
        {
            "all_requests": all_requests,
            "categories": categories,
        },
    )


@user_passes_test(is_admin, login_url="login")
def take_in_progress_view(request, pk):
    design_request = get_object_or_404(DesignRequest, pk=pk)
    if design_request.status != DesignRequest.STATUS_NEW:
        raise Http404("Статус можно изменить только у заявки в статусе «Новая».")

    if request.method == "POST":
        form = TakeInProgressForm(request.POST, instance=design_request)
        if form.is_valid():
            req = form.save(commit=False)
            req.status = DesignRequest.STATUS_IN_PROGRESS
            req.save()
            messages.success(
                request, f"Заявка «{req.title}» переведена в статус «Принято в работу»."
            )
            return redirect("panelka_admina")
    else:
        form = TakeInProgressForm(instance=design_request)

    return render(
        request,
        "main/request_take.html",
        {"form": form, "design_request": design_request},
    )


@user_passes_test(is_admin, login_url="login")
def complete_request_view(request, pk):
    design_request = get_object_or_404(DesignRequest, pk=pk)
    if design_request.status != DesignRequest.STATUS_NEW:
        raise Http404("Статус можно изменить только у заявки в статусе «Новая».")

    if request.method == "POST":
        form = CompleteRequestForm(request.POST, request.FILES, instance=design_request)
        if form.is_valid():
            req = form.save(commit=False)
            req.status = DesignRequest.STATUS_DONE
            req.save()
            messages.success(
                request, f"Заявка «{req.title}» переведена в статус «Выполнено»."
            )
            return redirect("panelka_admina")
    else:
        form = CompleteRequestForm(instance=design_request)

    return render(
        request,
        "main/request_complete.html",
        {"form": form, "design_request": design_request},
    )


@user_passes_test(is_admin, login_url="login")
def category_create_view(request):
    if request.method == "POST":
        form = CategoryForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Категория добавлена.")
            return redirect("panelka_admina")
    else:
        form = CategoryForm()
    return render(request, "main/sozdanie_categorii.html", {"form": form})


@user_passes_test(is_admin, login_url="login")
def category_delete_view(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == "POST":
        category.delete()
        messages.success(request, "Категория и связанные заявки удалены.")
        return redirect("panelka_admina")
    return render(
        request,
        "main/udalenie_categorii.html",
        {"category": category},
    )