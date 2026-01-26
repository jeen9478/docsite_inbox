from django.db import models

class Document(models.Model):

    TYPE_CHOICES = [('internal','ภายใน'),('external','ภายนอก')]
    SECRET_CHOICES = [
        ('normal','ปกติ'),
        ('secret','ลับ'),
        ('verysecret','ลับมาก'),
        ('topsecret','ลับที่สุด')
    ]
    URGENCY_CHOICES = [
        ('normal','ปกติ'),
        ('urgent','ด่วน'),
        ('veryurgent','ด่วนมาก'),
        ('topurgent','ด่วนที่สุด')
    ]

    doc_no = models.CharField(primary_key=True, max_length=50,unique=True)
    date = models.DateField()
    from_org = models.CharField(max_length=255, blank=True)
    to_org = models.CharField(max_length=255, blank=True)
    officer = models.CharField(max_length=100, blank=True)
    subject = models.CharField(max_length=255)
    department = models.CharField(max_length=100)
    urgency = models.CharField(max_length=20)
    doc_type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    secret_level = models.CharField(max_length=12, choices=SECRET_CHOICES)
    urgency = models.CharField(max_length=12, choices=URGENCY_CHOICES)
    remark = models.TextField(blank=True)

    file = models.FileField(upload_to='uploads/', null=True, blank=True)

    def __str__(self):
        return self.subject
