from django.shortcuts import redirect, render


def home(request):
    """Public landing page; signed-in users go straight to their wardrobe."""
    if request.user.is_authenticated:
        return redirect("wardrobe:closet")
    return render(request, "landing.html")
