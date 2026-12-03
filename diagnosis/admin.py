from django.contrib import admin
from .models import Symptom, Disease, Rule

@admin.register(Symptom)
class SymptomAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'question_text')
    search_fields = ('code', 'name')

@admin.register(Disease)
class DiseaseAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)

@admin.register(Rule)
class RuleAdmin(admin.ModelAdmin):
    list_display = ('name', 'disease', 'weight')
    list_filter = ('disease',)
    filter_horizontal = ('required_symptoms',)