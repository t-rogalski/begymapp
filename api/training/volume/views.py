from django.shortcuts import get_object_or_404
from drf_spectacular.utils import extend_schema
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from fitness.models import TrainingPlan

from .serializers import PlanVolumeSerializer, VolumePreviewRequestSerializer
from .service import calculate_plan_volume, calculate_preview_volume


@extend_schema(responses={200: PlanVolumeSerializer})
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def plan_volume(request, plan_id):
    plan = get_object_or_404(TrainingPlan, id=plan_id, user=request.user)
    return Response(PlanVolumeSerializer(
        calculate_plan_volume(plan, goal=request.user.goal),
    ).data)


@extend_schema(
    request=VolumePreviewRequestSerializer,
    responses={200: PlanVolumeSerializer},
)
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def volume_preview(request):
    serializer = VolumePreviewRequestSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    data = serializer.validated_data
    volume = calculate_preview_volume(
        data['sessions'], goal=data.get('goal') or request.user.goal,
        experience_level=data.get('experience_level') or request.user.experience_level,
    )
    return Response(PlanVolumeSerializer(volume).data)
