from django.shortcuts import render

# Create your views here.

from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .forms import Gs_ProfileUpdateForm
from user_profile.models import Gs_UserProfile
from django.shortcuts import get_object_or_404
#from django.contrib.auth.models import User


@login_required
def gs_profile_update(request, pk):
    if request.user.pk != pk:
        return redirect("user_profile:gs_update", pk=request.user.pk)

    profile, created = Gs_UserProfile.objects.get_or_create(user=request.user)

    form = Gs_ProfileUpdateForm(
        request.POST or None,
        request.FILES or None,
        instance= profile
    )

    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("user_profile:gs_public_view", username=request.user.username)

    return render(request, "user_profile/gs_update.html", {
        "form": form,
        "profile": profile,
        "user_obj": request.user,
    })

#Profile View
def gs_public_profile(request, username):
    profile = get_object_or_404(
        Gs_UserProfile,
        user__username=username
    )

    return render(request, "user_profile/gs_public_view.html", {
        "user_obj": profile.user,
        "profile": profile,
    }) 
    
    
def gs_public_profile_pk(request, pk):
    profile = get_object_or_404(
        Gs_UserProfile,
        pk=pk
    )

    return render(request, "user_profile/gs_public_view.html", {
        "user_obj": profile.user,
        "profile": profile,
    }) 