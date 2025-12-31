from django.shortcuts import render, get_object_or_404
from django.http import StreamingHttpResponse
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Count
from django.db.models.functions import TruncDate

from .models import (
    Etudiant,
    Infraction,
    Notification,
    ClasseTenueNonConforme
)

from Vision.ia.stream import gen_frames
import json



# =========================
# SÉCURITÉ : ADMIN UNIQUEMENT
# =========================
def admin_only(user):
    return user.is_superuser


# =========================
# STREAMING VIDÉO (MJPEG)
# =========================
@login_required
@user_passes_test(admin_only)
def video_stream(request):
    return StreamingHttpResponse(
        gen_frames(),
        content_type='multipart/x-mixed-replace; boundary=frame'
    )


# =========================
# DASHBOARD ACCUEIL
# =========================
@login_required
@user_passes_test(admin_only)
def home(request):
    return render(request, 'dashboard/home.html')


# =========================
# LISTE DES ÉTUDIANTS
# =========================
@login_required
@user_passes_test(admin_only)
def etudiants(request):
    return render(request, 'dashboard/etudiants.html', {
        'etudiants': Etudiant.objects.all()
    })


# =========================
# LISTE DES INFRACTIONS
# =========================
@login_required
@user_passes_test(admin_only)
def infractions(request):
    return render(request, 'dashboard/infractions.html', {
        'infractions': Infraction.objects
            .select_related('etudiant', 'classe')
            .order_by('-date')
    })


# =========================
# NOTIFICATIONS RÉCIDIVISTES
# =========================
@login_required
@user_passes_test(admin_only)
def recidivistes(request):
    return render(request, 'dashboard/recidivistes.html', {
        'notifications': Notification.objects
            .select_related('infraction__etudiant')
            .order_by('-date')
    })


# =========================
# STATISTIQUES
# =========================
@login_required
@user_passes_test(admin_only)
def statistiques(request):

    # ============================
    # 1. Infractions par jour
    # ============================
    par_jour = (
        Infraction.objects
        .annotate(jour=TruncDate('date'))
        .values('jour')
        .annotate(total=Count('idinf'))
        .order_by('jour')
    )

    data_jour = {
        'labels': [str(x['jour']) for x in par_jour],
        'datasets': [{
            'label': 'Infractions par jour',
            'data': [x['total'] for x in par_jour],
        }]
    }

    # ============================
    # 2. Répartition par CLASSE de tenue
    # ============================
    par_classe = (
        Infraction.objects
        .values('classe__nomclass')
        .annotate(total=Count('idinf'))
        .order_by('-total')
    )

    data_par_classe = {
        'labels': [x['classe__nomclass'] for x in par_classe],
        'datasets': [{
            'data': [x['total'] for x in par_classe],
        }]
    }

    # ============================
    # 3. Infractions par FACULTÉ
    # ============================
    par_faculte = (
        Infraction.objects
        .filter(etudiant__isnull=False)
        .values('etudiant__faculte')
        .annotate(total=Count('idinf'))
        .order_by('-total')
    )

    data_par_faculte = {
        'labels': [x['etudiant__faculte'] for x in par_faculte],
        'datasets': [{
            'data': [x['total'] for x in par_faculte],
        }]
    }

    # ============================
    # 4. Cartes de synthèse (KPI)
    # ============================
    total_detections = Infraction.objects.count()

    nb_jours = par_jour.count()
    avg_daily = round(total_detections / nb_jours, 2) if nb_jours > 0 else 0

    total_etudiants = Etudiant.objects.count()
    recidivistes = (
        Etudiant.objects
        .annotate(nb=Count('infraction'))
        .filter(nb__gte=3)
        .count()
    )

    recidivism_rate = round(
        (recidivistes / total_etudiants) * 100, 2
    ) if total_etudiants > 0 else 0

    # ============================
    # 5. Render
    # ============================
    return render(request, 'dashboard/statistiques.html', {
        'data_jour': json.dumps(data_jour),
        'data_par_classe': json.dumps(data_par_classe),
        'data_par_faculte': json.dumps(data_par_faculte),

        'total_detections': total_detections,
        'avg_daily': avg_daily,
        'recidivism_rate': recidivism_rate,
    })


# =========================
# FICHE ÉTUDIANT (TIMELINE)
# =========================
@login_required
@user_passes_test(admin_only)
def fiche_etudiant(request, mat):
    etudiant = get_object_or_404(Etudiant, mat=mat)
    infractions = (
        etudiant.infraction_set
        .select_related('classe')
        .order_by('-date')
    )

    return render(request, 'dashboard/fiche_etudiant.html', {
        'etudiant': etudiant,
        'infractions': infractions
    })
