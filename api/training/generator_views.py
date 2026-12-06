from drf_spectacular.utils import extend_schema
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .generator_serializers import (
    GeneratePlanRequestSerializer,
    GeneratedPlanSerializer,
)
from .generator_service import generate_plan


@extend_schema(
    request=GeneratePlanRequestSerializer,
    responses={200: GeneratedPlanSerializer},
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def generate_training_plan(request):
    request_serializer = GeneratePlanRequestSerializer(
        data=request.data,
        context={'request': request},
    )
    request_serializer.is_valid(raise_exception=True)
    plan = generate_plan(
        training_days=request_serializer.validated_data['training_days'],
        experience_level=request_serializer.validated_data['experience_level'],
        user_form_data=request_serializer.validated_data,
    )
    return Response(GeneratedPlanSerializer(plan).data)
