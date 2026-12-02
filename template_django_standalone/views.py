from django.http import JsonResponse


def root_view(request):
    return JsonResponse({"service": "template-django-standalone", "status": "ok"})
