from django.shortcuts import render, redirect

#imports
from django.contrib.auth import login, authenticate
from .forms import Gs_User_SignupForm, Gs_CustomAuthenticationForm
from django.contrib.auth import logout
from .models import Gs_User_Signup


# Create your views here.

#SignUp
def usersignup(request):
    if request.method == "POST":
        form = Gs_User_SignupForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("user_profile:gs_update", pk=user.pk)
    else:
        form = Gs_User_SignupForm()

    return render(request, "usersignup/gs_signup.html", {"form": form})



def login_view(request):
    form = Gs_CustomAuthenticationForm(request, data=request.POST or None)

    if request.method == "POST" and form.is_valid():
        identifier = form.cleaned_data["username"]
        password = form.cleaned_data["password"]
        username = None

        # Login with email
        if "@" in identifier:
            try:
                username = Gs_User_Signup.objects.get(email=identifier).username
            except Gs_User_Signup.DoesNotExist:
                pass

        # Login with phone number
        elif identifier.replace("+", "").replace(" ", "").isdigit():
            try:
                username = Gs_User_Signup.objects.get(phone_number=identifier).username
            except Gs_User_Signup.DoesNotExist:
                pass

        # Login with username
        else:
            username = identifier

        if username:
            user = authenticate(request, username=username, password=password)
            if user:
                login(request, user)
                return redirect("posts:post_list")

        form.add_error(None, "Invalid credentials")

    return render(request, "usersignup/gs_login.html", {"form": form})


def logout_view(request):
    if request.method == "POST":
        logout(request)
        return redirect("home")

    return render(request, "usersignup/logout.html")