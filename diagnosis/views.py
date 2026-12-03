from django.shortcuts import render, redirect
from .models import Symptom
from .reasoning import WorkingMemory, InferenceEngine

def diagnostic_session_view(request):
    """
    Presents the symptom questionnaire to the farmer.
    Allows answering Yes, No, or Don't know for each symptom.
    """
    symptoms = Symptom.objects.all()

    if request.method == 'POST':
        # Collect responses from form submission
        responses = {}
        for symptom in symptoms:
            answer = request.POST.get(symptom.code)
            if answer in ['yes', 'no', 'dont_know']:
                responses[symptom.code] = answer

        # Store working memory responses in Django session
        request.session['diagnostic_responses'] = responses
        return redirect('diagnostic_result')

    context = {
        'symptoms': symptoms
    }
    return render(request, 'diagnosis/questionnaire.html', context)


def diagnostic_result_view(request):
    """
    Retrieves responses from session, executes the forward-chaining inference engine,
    and displays diagnosis results along with the explanation facility.
    """
    responses = request.session.get('diagnostic_responses', {})

    # Initialize working memory and inference engine
    wm = WorkingMemory(responses)
    engine = InferenceEngine(wm)
    evaluation_result = engine.evaluate()

    context = {
        'evaluation': evaluation_result,
        'responses': responses,
    }
    return render(request, 'diagnosis/result.html', context)