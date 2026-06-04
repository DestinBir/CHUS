from django.db import models
from django.conf import settings

class Church(models.Model):
    nom = models.CharField(max_length=255)
    description = models.CharField(max_length=200)
    adresse = models.CharField(max_length=255, blank=True, null=True)
    status = models.CharField(max_length=255, choices=(('Active', 'Active'), ('Inactive', 'Inactive')), default='Inactive')
    
    def __str__(self):
        return self.nom
    
    class Meta:
        verbose_name = "Eglise"
        verbose_name_plural = "Eglises"
        
class Entry(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=255, choices=(('En attente', 'En attente'), ('Valide', 'Valide'), ('Rejete', 'Rejete')), default='En attente')
    description = models.TextField(blank=True, null=True)
    operator = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    # eglise = models.ForeignKey(Church, on_delete=models.CASCADE)
    
    
    def __str__(self):
        return f'{self.created_at.date()} - {self.operator}'
    
    def name(self):
        return f'{self.created_at.date()} - {self.operator}'
    
    class Meta:
        verbose_name = "Entree"
        verbose_name_plural = "Entrees"
        
    def valider(self):
        self.status = 'Valide'
        self.save()
    
    def rejeter(self):
        self.status = 'Rejete'
        self.save()
        
    def get_total_usd(self):
        total = 0
        for row in self.rowentry_set.all():
            if row.devise == 'USD':
                total += row.montant
        return total
    
    def get_total_cdf(self):
        total = 0
        for row in self.rowentry_set.all():
            if row.devise == 'CDF':
                total += row.montant
        return total
    
        
class RowEntry(models.Model):
    entry = models.ForeignKey(Entry, on_delete=models.CASCADE)
    type = models.CharField(max_length=255, choices=(
        ('Offrandes Ecodim', 'Offrandes Ecodim'),
        ('Loyers Hebdomadaires', 'Loyers Hebdomadaires'),
        ('Loyers Mensuels', 'Loyers Mensuels'),
        ('Offrandes Ordinaires', 'Offrandes Ordinaires'),
        ('Dîmes', 'Dîmes'),
        ('Actions de Grâce', 'Actions de Grâce'), 
        ('Contribution', 'Contribution'),
        ('Autres', 'Autres')
    ))
    devise = models.CharField(max_length=255, choices=(('USD', 'USD'), ('CDF', 'CDF')), default='USD')
    montant = models.IntegerField()
    
    def __str__(self):
        return f'{self.type} - {self.montant} - {self.devise}'
    
    class Meta:
        verbose_name = "Ligne d'entrée"
        verbose_name_plural = "Lignes d'entree"
    
class Exit(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    description = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=255, choices=(('En attente', 'En attente'), ('Valide', 'Valide'), ('Rejete', 'Rejete')), default='En attente')
    operator = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    # eglise = models.ForeignKey(Church, on_delete=models.CASCADE)
    
    def __str__(self):
        return f'{self.created_at.date()} - {self.operator}'
    
    def name(self):
        return f'{self.created_at.date()} - {self.operator}'
    
    class Meta:
        verbose_name = "Sortie"
        verbose_name_plural = "Sorties"
        
    def valider(self):
        self.status = 'Valide'
        self.save()
    
    def rejeter(self):
        self.status = 'Rejete'
        self.save()
    
    def get_total_usd(self):
        total = 0
        for row in self.rowexit_set.all():
            if row.devise == 'USD':
                total += row.montant
        return total

    def get_total_cdf(self):
        total = 0
        for row in self.rowexit_set.all():
            if row.devise == 'CDF':
                total += row.montant
        return total
    
class RowExit(models.Model):
    exit = models.ForeignKey(Exit, on_delete=models.CASCADE)
    type = models.CharField(max_length=255, choices=(
        ('Cash power', 'Cash power'),
        ('Transports Choristes et protocole', 'Transports Choristes et protocole'),
        ('Cafeteria Pasteurs', 'Cafeteria Pasteurs'),
        ('Cafeteria choristes & protocoles', 'Cafeteria choristes & protocoles'),
        ('Réception de nouveaux venus', 'Réception de nouveaux venus'),
        ('Loyers résidences Pasteurs', 'Loyers résidences Pasteurs'),
        ('Loyer Eglises', 'Loyer Eglises'),
        ('Achat Parcelle', 'Achat Parcelle'),
        ('Fourniture de Bureau', 'Fourniture de Bureau'),
        ('Musique', 'Musique'),
        ('Achat produits d\'entretien toilette', 'Achat produits d\'entretien toilette'),
        ('Assistance sociale', 'Assistance sociale'),
        ('Abonnement Internet', 'Abonnement Internet'),
        ('Imprévu', 'Imprévu'),
        ('Salaires Pastoraux', 'Salaires Pastoraux'),
        ('Salaire secrétaire', 'Salaire secrétaire'),
        ('Restauration Pasteur', 'Restauration Pasteur'),
        ('Gardien', 'Gardien')
    ))
    devise = models.CharField(max_length=255, choices=(('USD', 'USD'), ('CDF', 'CDF')), default='USD')
    montant = models.IntegerField()
    
    def __str__(self):
        return f'{self.type} - {self.montant} - {self.devise}'
    
    class Meta:
        verbose_name = "Ligne de sortie"
        verbose_name_plural = "Lignes de sortie"
        
