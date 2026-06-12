from django.shortcuts import render

from .forms import LogUploadForm
from .services import analyze_uploaded_file


def index(request):
    result = None
    if request.method == 'POST':
        form = LogUploadForm(request.POST, request.FILES)
        if form.is_valid():
            result = analyze_uploaded_file(
                form.cleaned_data['log_file'],
                form.cleaned_data.get('context_notes', ''),
            )
    else:
        form = LogUploadForm()

    return render(
        request,
        'analyzer/index.html',
        {
            'form': form,
            'result': result,
        },
    )
