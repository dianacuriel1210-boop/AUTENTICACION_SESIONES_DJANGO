from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.views.decorators.http import require_POST


def inicio(request):
    return redirect("privado" if request.user.is_authenticated else "login")


def iniciar_sesion(request):
    # Crea una sesión anónima antes de autenticar para poder observar su rotación.
    if not request.session.session_key:
        request.session["sesion_anonima_creada"] = True
        request.session.save()

    if request.user.is_authenticated:
        return redirect("privado")

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)  # Django rota el identificador de sesión.
            return redirect("privado")
        messages.error(request, "Usuario o contraseña incorrectos. Inténtalo de nuevo.")

    return render(request, "cuentas/login.html")


@login_required
def pagina_privada(request):
    return render(request, "cuentas/privado.html")


@require_POST
def cerrar_sesion(request):
    logout(request)
    messages.success(request, "Sesión cerrada correctamente.")
    return redirect("login")
