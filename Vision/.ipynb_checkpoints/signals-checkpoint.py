from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Infraction, Notification

@receiver(post_save, sender=Infraction)
def creer_notification_recidive(sender, instance, created, **kwargs):

    if not created:
        return

    if not instance.etudiant:
        return

    etudiant = instance.etudiant
    nb = etudiant.infraction_set.count()

    if nb >= 3:
        existe = Notification.objects.filter(
            infraction__etudiant=etudiant
        ).exists()

        if not existe:
            Notification.objects.create(
                infraction=instance
            )
