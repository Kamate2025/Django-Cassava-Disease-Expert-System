from django.core.management.base import BaseCommand
from diagnosis.models import Symptom, Disease, Rule

class Command(BaseCommand):
    help = 'Seeds the database with verified NARO/IITA cassava diseases, symptoms, and rules.'

    def handle(self, *args, **kwargs):
        self.stdout.write("Seeding verified agricultural knowledge base...")

        # Clear existing rules/diseases/symptoms to prevent duplicates during testing
        Rule.objects.all().delete()
        Disease.objects.all().delete()
        Symptom.objects.all().delete()

        # 1. Create Symptoms
        s_mosaic = Symptom.objects.create(
            code="LEAF_MOSAIC",
            name="Yellow or green mosaic patterns on leaves",
            question_text="Are there mottled yellow and green patches or a mosaic pattern visible on the young cassava leaves?"
        )
        s_distortion = Symptom.objects.create(
            code="LEAF_DISTORTION",
            name="Leaf distortion and curling",
            question_text="Are the leaves distorted, puckered, or curled downward/upward at the edges?"
        )
        s_stunted = Symptom.objects.create(
            code="STUNTED_GROWTH",
            name="Overall stunted plant growth",
            question_text="Is the affected cassava plant noticeably stunted or smaller compared to healthy neighboring plants?"
        )
        s_stem_streaks = Symptom.objects.create(
            code="STEM_STREAKS",
            name="Brown streaks on stems",
            question_text="Are there dark brown or black streaks/lesions visible on the surface of the green stems?"
        )
        s_root_necrosis = Symptom.objects.create(
            code="ROOT_NECROSIS",
            name="Brown dry rot inside roots",
            question_text="When cut open, do the storage roots show dry, brown necrotic corky rots?"
        )

        # 2. Create Diseases with NARO/IITA Source Attribution
        cmd = Disease.objects.create(
            name="Cassava Mosaic Disease (CMD)",
            description="Caused by Cassava Mosaic Begomoviruses (CMVs) and transmitted by whiteflies (Bemisia tabaci) and infected planting cuttings. It causes severe chlorosis, leaf distortion, and reduced yield.",
            management_advice="1. Use certified disease-free stem cuttings.\n2. Plant resistant varieties recommended by NARO (e.g., NAROCAS series or NASE series).\n3. Rogue (pull up and destroy) infected plants showing symptoms early in the season to reduce spread.",
            sources="National Agricultural Research Organisation (NARO) Uganda & International Institute of Tropical Agriculture (IITA)."
        )

        cbsd = Disease.objects.create(
            name="Cassava Brown Streak Disease (CBSD)",
            description="Caused by Cassava Brown Streak Viruses (CBSVs) transmitted by whiteflies and infected cuttings. It is particularly dangerous because it destroys the edible root tubers internally while the plant may still look green above ground.",
            management_advice="1. Select planting material only from healthy, symptom-free plants.\n2. Harvest early if symptoms appear on stems or leaves to salvage unaffected root parts.\n3. Grow tolerant varieties released by agricultural extension services.",
            sources="NARO / Plant Village / FAO Agricultural Guidelines for East Africa."
        )

        # 3. Create Production Rules (Linking Diseases to Required Symptoms)
        # Rule 1 for CMD: Leaf mosaic + Leaf distortion
        rule_cmd_1 = Rule.objects.create(
            disease=cmd,
            name="CMD Rule - Foliar Symptoms",
            weight=0.9
        )
        rule_cmd_1.required_symptoms.add(s_mosaic, s_distortion)

        # Rule 2 for CMD: Severe presentation with stunting
        rule_cmd_2 = Rule.objects.create(
            disease=cmd,
            name="CMD Rule - Severe Stunting",
            weight=1.0
        )
        rule_cmd_2.required_symptoms.add(s_mosaic, s_stunted)

        # Rule 1 for CBSD: Stem streaks leading to root necrosis
        rule_cbsd_1 = Rule.objects.create(
            disease=cbsd,
            name="CBSD Rule - Vascular and Root Damage",
            weight=0.95
        )
        rule_cbsd_1.required_symptoms.add(s_stem_streaks, s_root_necrosis)

        self.stdout.write(self.style.SUCCESS("Successfully seeded 5 symptoms, 2 diseases, and 3 production rules!"))