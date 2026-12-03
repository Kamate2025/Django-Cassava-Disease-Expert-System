from .models import Rule, Symptom, Disease

class WorkingMemory:
    """
    Stores the facts collected during a single diagnostic session.
    Distinguishes between Yes (present), No (absent), and Don't know (uncertain).
    """
    def __init__(self, responses=None):
        # responses format: { symptom_code: 'yes' / 'no' / 'dont_know' }
        self.responses = responses or {}

    def get_status(self, symptom_code):
        return self.responses.get(symptom_code, 'unasked')


class InferenceEngine:
    """
    Implements forward chaining to evaluate production rules against working memory facts.
    """
    def __init__(self, working_memory):
        self.wm = working_memory

    def evaluate(self):
        """
        Evaluates all rules in the knowledge base using forward chaining.
        Returns a list of matched diagnoses with supporting evidence and explanations.
        """
        rules = Rule.objects.prefetch_related('required_symptoms', 'disease').all()
        matched_results = []
        insufficient_evidence = False

        # Track evaluated symptoms
        answered_yes = [code for code, ans in self.wm.responses.items() if ans == 'yes']

        if not answered_yes:
            return {
                'diagnoses': [],
                'status': 'insufficient',
                'explanation': "No symptoms were reported as present. Therefore, no disease diagnosis can be derived."
            }

        disease_matches = {}

        for rule in rules:
            required = list(rule.required_symptoms.all())
            if not required:
                continue

            # Check if all required symptoms for this rule are answered 'yes' in working memory
            all_present = True
            missing_symptoms = []
            unknown_symptoms = []

            for symptom in required:
                status = self.wm.get_status(symptom.code)
                if status == 'yes':
                    continue
                elif status == 'dont_know':
                    unknown_symptoms.append(symptom)
                    all_present = False
                else: # 'no' or 'unasked'
                    all_present = False
                    missing_symptoms.append(symptom)

            # Forward Chaining Evaluation
            if all_present:
                # Rule fully fired!
                d_id = rule.disease.id
                if d_id not in disease_matches:
                    disease_matches[d_id] = {
                        'disease': rule.disease,
                        'score': 0.0,
                        'matched_rules': [],
                        'supporting_symptoms': required
                    }
                
                disease_matches[d_id]['score'] += rule.weight
                disease_matches[d_id]['matched_rules'].append(rule.name)

            elif unknown_symptoms and not missing_symptoms:
                # Partial match / uncertainty handling (some symptoms are unknown)
                d_id = rule.disease.id
                if d_id not in disease_matches:
                    disease_matches[d_id] = {
                        'disease': rule.disease,
                        'score': 0.0,
                        'matched_rules': [],
                        'supporting_symptoms': required
                    }
                # Contribute a fractional score for uncertain matches
                disease_matches[d_id]['score'] += (rule.weight * 0.5)
                disease_matches[d_id]['matched_rules'].append(f"{rule.name} (Partial/Uncertain evidence)")

        # Format final results
        formatted_diagnoses = []
        for d_id, data in disease_matches.items():
            formatted_diagnoses.append({
                'disease': data['disease'],
                'confidence_score': round(data['score'], 2),
                'matched_rules': data['matched_rules'],
                'supporting_symptoms': data['supporting_symptoms']
            })

        # Sort by confidence score descending
        formatted_diagnoses.sort(key=lambda x: x['confidence_score'], reverse=True)

        status = 'success' if formatted_diagnoses else 'insufficient'
        
        return {
            'diagnoses': formatted_diagnoses,
            'status': status,
            'explanation': self._generate_explanation(formatted_diagnoses)
        }

    def _generate_explanation(self, diagnoses):
        """
        Explanation facility: Generates a clear audit trail explaining how conclusions were reached.
        """
        if not diagnoses:
            return "The inference engine evaluated the reported symptoms against all production rules in the knowledge base, but no rules were fully satisfied. The evidence is insufficient to diagnose a specific disease."
        
        explanation_text = "The inference engine applied forward chaining using the symptoms reported in working memory. "
        for diag in diagnoses:
            disease_name = diag['disease'].name
            rules_str = ", ".join(diag['matched_rules'])
            explanation_text += f"'{disease_name}' was concluded because the following rules matched: [{rules_str}]. "
        
        return explanation_text