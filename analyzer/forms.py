from django import forms


class LogUploadForm(forms.Form):
    log_file = forms.FileField(
        label='File',
        widget=forms.ClearableFileInput(
            attrs={
                'class': 'file-input',
                'accept': '*/*',
            }
        ),
    )
    context_notes = forms.CharField(
        label='Context',
        required=False,
        widget=forms.Textarea(
            attrs={
                'class': 'context-input',
                'rows': 4,
                'placeholder': 'Namespace, pod name, recent deployment, or cluster symptoms',
            }
        ),
    )

    def clean_log_file(self):
        uploaded_file = self.cleaned_data['log_file']
        max_size = 25 * 1024 * 1024
        if uploaded_file.size > max_size:
            raise forms.ValidationError('Maximum file size is 25 MB.')
        return uploaded_file
