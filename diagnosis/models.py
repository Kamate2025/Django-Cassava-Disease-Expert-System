from django.db import models

class Symptom(models.Model):
    """
    Represents an observable symptom on a cassava plant.
    Example: 'Leaf yellowing/mosaic pattern', 'Brown streaks on stems'.
    """
    code = models.CharField(max_length=50, unique=True, help_text="Short unique identifier, e.g., LEAF_MOSAIC")
    name = models.CharField(max_length=255, help_text="Common name of the symptom")
    question_text = models.TextField(help_text="Plain English question asked to the farmer, e.g., 'Are there yellow or green mosaic patches on the leaves?'")

    def __str__(self):
        return f"{self.code}: {self.name}"


class Disease(models.Model):
    """
    Represents a diagnosed cassava plant condition or disease.
    Example: Cassava Mosaic Disease (CMD), Cassava Brown Streak Disease (CBSD).
    """
    name = models.CharField(max_length=255, unique=True)
    description = models.TextField(help_text="Detailed description of the disease and its impact.")
    management_advice = models.TextField(help_text="Source-supported management and control recommendations.")
    sources = models.TextField(help_text="Credible agricultural references/sources for this knowledge.")

    def __str__(self):
        return self.name


class Rule(models.Model):
    """
    Represents a production rule (IF symptoms THEN Disease).
    For forward chaining, a rule evaluates whether reported symptoms trigger this disease conclusion.
    """
    disease = models.ForeignKey(Disease, on_delete=models.CASCADE, related_name='rules')
    name = models.CharField(max_length=255, help_text="Descriptive title of the rule, e.g., 'CMD Rule 1'")
    required_symptoms = models.ManyToManyField(Symptom, related_name='rules', help_text="Symptoms that must be present to trigger this disease conclusion.")
    weight = models.FloatField(default=1.0, help_text="Confidence weight or certainty factor contribution for this rule.")

    def __str__(self):
        return f"Rule for {self.disease.name} ({self.name})"