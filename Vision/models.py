from django.db import models

# =========================
# ÉTUDIANT
# =========================
class Etudiant(models.Model):
    mat = models.CharField(max_length=10, primary_key=True)
    nom = models.CharField(max_length=20)
    prenom = models.CharField(max_length=20)
    faculte = models.CharField(max_length=20)
    filiere = models.CharField(max_length=20)
    promotion = models.CharField(max_length=15)
    photo = models.ImageField(upload_to='photos_etudiants/')
    datenaiss = models.DateField()
    numeros = models.CharField(max_length=10)

    def __str__(self):
        return f"{self.mat} - {self.nom} {self.prenom}"

    # =========================
    # RÉCIDIVE (LOGIQUE MÉTIER)
    # =========================
    def nombre_infractions(self):
        return self.infraction_set.count()

    def est_recidiviste(self, seuil=3):
        return self.nombre_infractions() >= seuil


# =========================
# CLASSE TENUE
# =========================
class ClasseTenueNonConforme(models.Model):
    idclass = models.AutoField(primary_key=True)
    nomclass = models.CharField(max_length=15)
    description = models.TextField()

    def __str__(self):
        return self.nomclass


# =========================
# INFRACTION
# =========================
class Infraction(models.Model):
    idinf = models.AutoField(primary_key=True)
    etudiant = models.ForeignKey(
        Etudiant,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    classe = models.ForeignKey(
        ClasseTenueNonConforme,
        on_delete=models.CASCADE
    )
    preuvephoto = models.ImageField(upload_to='preuves_infractions/')
    date = models.DateTimeField(auto_now_add=True)
    description = models.TextField()
    reconnu = models.BooleanField(default=False)

    def __str__(self):
        return f"Infraction {self.idinf} - Reconnu: {self.reconnu}"

    # =========================
    # NIVEAU D’INFRACTION
    # =========================
    def niveau(self):
        if self.etudiant:
            nb = self.etudiant.nombre_infractions()
            if nb >= 3:
                return "RÉCIDIVE"
            elif nb == 2:
                return "AVERTISSEMENT"
            return "INFO"
        return "INCONNU"


# =========================
# NOTIFICATION
# =========================
class Notification(models.Model):
    idnot = models.AutoField(primary_key=True)
    infraction = models.ForeignKey(
        Infraction,
        on_delete=models.CASCADE
    )
    date = models.DateTimeField(auto_now_add=True)
    lu = models.BooleanField(default=False)

    def __str__(self):
        return f"Notification {self.idnot}"
