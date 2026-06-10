from django import forms
from .models import LeaveRequest, Leave, Imam

class LeaveRequestForm(forms.ModelForm):
    class Meta:
        model = LeaveRequest
        fields = ['leave', 'start_date', 'end_date']

    def __init__(self, *args, **kwargs):
        super(LeaveRequestForm, self).__init__(*args, **kwargs)
        self.fields['leave'].queryset = Leave.objects.all()
        self.fields['leave'].label = "Leave Type"
        self.fields['start_date'].widget = forms.DateInput(attrs={'type': 'date'})
        self.fields['end_date'].widget = forms.DateInput(attrs={'type': 'date'})

class ImamProfileForm(forms.ModelForm):
    class Meta:
        model = Imam
        fields = ['phone_number', 'address']