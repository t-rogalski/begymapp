from django.urls import include, path

from api.training.exercise_views import exercise_detail, exercise_list
from api.training.generator_views import generate_training_plan
from api.training.volume.views import volume_preview

urlpatterns = [
    path('auth/', include('api.authentication.urls')),
    path('generate/', generate_training_plan, name='generate_training_plan'),
    path('exercises/', exercise_list, name='exercise_list'),
    path(
        'exercises/<int:exercise_id>/',
        exercise_detail,
        name='exercise_detail',
    ),
    path('plans/', include('api.training.urls')),
    path('volume/preview/', volume_preview, name='volume_preview'),
]