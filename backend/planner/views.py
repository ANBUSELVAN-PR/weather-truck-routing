import os

from asgiref.sync import async_to_sync
from django.http import JsonResponse
from rest_framework.decorators import api_view, throttle_classes
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle

from .serializers import PlanSerializer
from .services.planning import plan
from .services.tomtom import TomTomClient, TomTomError


class PlanRateThrottle(AnonRateThrottle):
    rate = "10/min"


def health(request):
    return JsonResponse({"status": "ok"})


@api_view(["POST"])
@throttle_classes([PlanRateThrottle])
def plan_trip(request):
    serializer = PlanSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    if not os.getenv("TOMTOM_API_KEY"):
        return Response({"error": "TomTom API key is not configured. Set TOMTOM_API_KEY in backend/.env."}, status=503)

    data = serializer.validated_data
    try:
        tomtom = TomTomClient()
        origin = async_to_sync(tomtom.geocode)(data["origin"])
        destination = async_to_sync(tomtom.geocode)(data["destination"])
        result = async_to_sync(plan)(origin, destination, data["departureTime"], data["loadWeightLb"], data["intervalMiles"])
        return Response(result)
    except TomTomError as error:
        return Response({"error": str(error)}, status=400)
    except ValueError as error:
        return Response({"error": str(error)}, status=400)
    except RuntimeError as error:
        return Response({"error": str(error)}, status=502)
