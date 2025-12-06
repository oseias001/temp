from django.db import models
from django.contrib.auth.models import User

class Scammer(models.Model):
    name = models.CharField(max_length=255, verbose_name="Nome")
    phone = models.CharField(max_length=20, null=True, blank=True)
    cpf = models.CharField(max_length=14, null=True, blank=True)
    is_approved = models.BooleanField(default=False, verbose_name="Aprovado")

    def __str__(self):
        return self.name

    @property
    def masked_phone(self):
        if not self.phone:
            return None
        # Remove caracteres não numéricos para processar
        clean_phone = ''.join(filter(str.isdigit, self.phone))
        
        # Formato (11) 9****-1234
        if len(clean_phone) >= 10: # DDD + número
            ddd = clean_phone[:2]
            final = clean_phone[-4:]
            first_digit = clean_phone[2] if len(clean_phone) == 11 else '' # Pega o 9 se existir
            
            # Formata: (XX) 9****-YYYY ou (XX) ****-YYYY
            if len(clean_phone) == 11:
                return f"({ddd}) {first_digit}****-{final}"
            else:
                return f"({ddd}) ****-{final}"
        return self.phone # Retorna original se formato for estranho

class Report(models.Model):
    scammer = models.ForeignKey(Scammer, on_delete=models.CASCADE, related_name='reports')
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Report by {self.author} on {self.scammer}"

class Evidence(models.Model):
    report = models.ForeignKey(Report, on_delete=models.CASCADE, related_name='evidences')
    image = models.ImageField(upload_to='evidences/')

class Validation(models.Model):
    scammer = models.ForeignKey(Scammer, on_delete=models.CASCADE, related_name='validations')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('scammer', 'user')
