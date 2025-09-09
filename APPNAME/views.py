from django.contrib.auth.models import User
from django.shortcuts import render
from django.conf import settings
from django.contrib import messages
from django.http import HttpResponseRedirect
from django.contrib.auth import authenticate, login, logout
import random
from django.core.mail import send_mail
from cryptography.fernet import Fernet
from mechanize import Browser
import favicon
from .models import Password

br = Browser()
br.set_handle_robots(False)
fernet = Fernet(settings.KEY)  

# глобален код за потвърждение (demo)
global_code = None
global_user = None


def home(request):
    if request.method == "POST":
        if "signup-form" in request.POST:
            username = request.POST.get("username")
            email = request.POST.get("email")
            password = request.POST.get("password")
            password2 = request.POST.get("password2")
            if password != password2:
                msg = "Please make sure you're using the same password!"
                messages.error(request, msg)
                return HttpResponseRedirect(request.path)
            elif User.objects.filter(username=username).exists():
                msg = f"{username} already exists!"
                messages.error(request, msg)
                return HttpResponseRedirect(request.path)
            elif User.objects.filter(email=email).exists():
                msg = f"{email} already exists!"
                messages.error(request, msg)
                return HttpResponseRedirect(request.path)
            else:
                User.objects.create_user(username, email, password)
                new_user = authenticate(request, username=username, password=password)
                if new_user is not None:
                    login(request, new_user)
                    msg = f"{username}. Thanks for subscribing."
                    messages.success(request, msg)
                    return HttpResponseRedirect(request.path)

        elif "logout" in request.POST:
            msg = f"{request.user}. You logged out."
            logout(request)
            messages.success(request, msg)
            return HttpResponseRedirect(request.path)

        elif "login-form" in request.POST:
            username = request.POST.get("username")
            password = request.POST.get("password")
            new_login = authenticate(request, username=username, password=password)
            if new_login is None:
                msg = "Login failed! Make sure you're using the right account."
                messages.error(request, msg)
                return HttpResponseRedirect(request.path)
            else:
                code = str(random.randint(100000, 999999))
                global global_code, global_user
                global_code = code
                global_user = new_login.username
                try:
                    send_mail(
                        "Django Password Manager: confirm email",
                        f"Your verification code is {code}.",
                        settings.EMAIL_HOST_USER,
                        [new_login.email],
                        fail_silently=False,
                    )
                    return render(request, "home.html", {
                        "code": True,
                        "user": new_login,
                    })
                except:
                    login(request, new_login)
                    msg = f"{new_login.username} welcome."
                    messages.success(request, msg)
                    return HttpResponseRedirect(request.path)

        elif "confirm" in request.POST:
            input_code = request.POST.get("code")
            user = request.POST.get("user")
            if input_code != global_code or user != global_user:
                msg = f"{input_code} is wrong!"
                messages.error(request, msg)
                return HttpResponseRedirect(request.path)
            else:
                login(request, User.objects.get(username=user))
                msg = f"{request.user} welcome again."
                messages.success(request, msg)
                return HttpResponseRedirect(request.path)

        elif "add-password" in request.POST:
            url = (request.POST.get("url") or "").strip()
            email = request.POST.get("email") or ""
            raw_password = request.POST.get("password") or ""

            # криптиране
            enc_email = fernet.encrypt(email.encode()).decode()
            enc_pass = fernet.encrypt(raw_password.encode()).decode()

            # нормализиран URL за mechanize
            open_url = url if url.startswith(("http://", "https://")) else ("https://" + url if url else "")

            # заглавие (title)
            try:
                if open_url:
                    br.open(open_url)
                    title = br.title() or (url or open_url)
                else:
                    title = url
            except:
                title = url

            # икона
            try:
                icon = favicon.get(open_url or url)[0].url
            except:
                icon = "https://cdn-icons-png.flaticon.com/128/1006/1006771.png"

            Password.objects.create(
                user=request.user,
                name=title,
                url=url,  # << записваме реалния URL в новото поле
                logo=icon,
                email=enc_email,
                password=enc_pass,
            )
            msg = f"{title} added successfully."
            messages.success(request, msg)
            return HttpResponseRedirect(request.path)

        elif "edit-password" in request.POST:
            pid = request.POST.get("password-id")
            name = (request.POST.get("name") or "").strip()
            url = (request.POST.get("url") or "").strip()
            email = request.POST.get("email") or ""
            raw_password = request.POST.get("password") or ""

            try:
                obj = Password.objects.get(id=pid, user=request.user)
            except Password.DoesNotExist:
                messages.error(request, "Item not found.")
                return HttpResponseRedirect(request.path)

            if name:
                obj.name = name

            if url:
                obj.url = url
                # опит за обновяване на title/icon по новия url
                try:
                    open_url = url if url.startswith(("http://", "https://")) else ("https://" + url)
                    br.open(open_url)
                    new_title = br.title() or url
                    obj.name = new_title
                except:
                    pass
                try:
                    obj.logo = favicon.get(open_url)[0].url
                except:
                    pass

            if email:
                obj.email = fernet.encrypt(email.encode()).decode()

            if raw_password:
                obj.password = fernet.encrypt(raw_password.encode()).decode()

            obj.save()
            messages.success(request, f"{obj.name} updated.")
            return HttpResponseRedirect(request.path)

        elif "delete" in request.POST:
            to_delete = request.POST.get("password-id")
            try:
                item = Password.objects.get(id=to_delete, user=request.user)
                name = item.name
                item.delete()
                msg = f"{name} deleted."
                messages.success(request, msg)
            except Password.DoesNotExist:
                messages.error(request, "Item not found.")
            return HttpResponseRedirect(request.path)

    context = {}
    if request.user.is_authenticated:
        passwords = Password.objects.filter(user=request.user)
        for p in passwords:
            # дешифриране за показване
            try:
                p.email = fernet.decrypt(p.email.encode()).decode()
            except:
                pass
            try:
                p.password = fernet.decrypt(p.password.encode()).decode()
            except:
                pass
            # p.url вече идва от БД (не правим временни атрибути)

        context = {"passwords": passwords}

    return render(request, "home.html", context)
