from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from .forms import RegistrationForm
from .models import DesignRequest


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
    return render(request, "main/profile.html")