from django.shortcuts import redirect
from django.views.decorators.http import require_POST


@require_POST
def analytics_consent(request):

    choice = request.POST.get('choice')

    if choice == 'accept':

        request.session['traffic_consent'] = True

    elif choice == 'decline':

        request.session['traffic_consent'] = False

        request.session.pop(
            'traffic_session_date',
            None
        )

    return redirect('home')
