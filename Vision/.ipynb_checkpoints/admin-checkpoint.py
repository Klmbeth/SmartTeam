from django.contrib import admin
from .models import Etudiant, ClasseTenueNonConforme, Infraction, Notification


# =========================
# ÉTUDIANT ADMIN
# =========================
@admin.register(Etudiant)
class EtudiantAdmin(admin.ModelAdmin):
    list_display = (
        'mat', 'nom', 'prenom',
        'faculte', 'filiere', 'promotion',
        'nombre_infractions', 'recidive_status'
    )
    search_fields = ('mat', 'nom', 'prenom')
    list_filter = ('faculte', 'filiere', 'promotion')

    def recidive_status(self, obj):
        return "⚠️ Récidiviste" if obj.est_recidiviste() else "OK"
    recidive_status.short_description = "Statut disciplinaire"


# =========================
# CLASSE TENUE ADMIN
# =========================
@admin.register(ClasseTenueNonConforme)
class ClasseTenueAdmin(admin.ModelAdmin):
    list_display = ('idclass', 'nomclass')
    search_fields = ('nomclass',)


# =========================
# INFRACTION ADMIN
# =========================
@admin.register(Infraction)
class InfractionAdmin(admin.ModelAdmin):
    list_display = (
        'idinf', 'etudiant',
        'classe', 'niveau',
        'reconnu', 'date'
    )
    list_filter = ('reconnu', 'classe', 'date')
    search_fields = ('etudiant__mat', 'classe__nomclass')


# =========================
# NOTIFICATION ADMIN
# =========================
@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('idnot', 'infraction', 'date', 'lu')
    list_filter = ('lu', 'date')