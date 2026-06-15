from django.conf import settings
from django.core.files.uploadedfile import SimpleUploadedFile
from django.http import Http404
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


def sample_result(request):
    sample_path = settings.BASE_DIR / 'sample_logs' / 'k8s_failure_sample.log'
    if not sample_path.exists():
        raise Http404('Sample log file was not found.')

    uploaded_file = SimpleUploadedFile(
        sample_path.name,
        sample_path.read_bytes(),
        content_type='text/plain',
    )
    result = analyze_uploaded_file(
        uploaded_file,
        'system integration test using sample Kubernetes failure log',
    )

    return render(
        request,
        'analyzer/index.html',
        {
            'form': LogUploadForm(),
            'result': result,
        },
    )
