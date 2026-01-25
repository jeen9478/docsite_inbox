from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from .models import Document
from .forms import DocumentForm
from django.db.models import Q
import os
from django.http import FileResponse, Http404
from django.shortcuts import render


def home(request):
    docs = Document.objects.all()

    q = request.GET.get('q', '')
    department = request.GET.get('department', '')
    secret = request.GET.get('secret', '')
    urgency = request.GET.get('urgency', '')
    start_date = request.GET.get('start_date', '')
    end_date = request.GET.get('end_date', '')

    if q:
        docs = docs.filter(subject__icontains=q) | docs.filter(doc_no__icontains=q)

    if department:
        docs = docs.filter(department=department)

    if secret:
        docs = docs.filter(secret_level=secret)

    if urgency:
        docs = docs.filter(urgency=urgency)

    # ⭐ กรองช่วงวันที่
    if start_date:
        docs = docs.filter(received_date__gte=start_date)

    if end_date:
        docs = docs.filter(received_date__lte=end_date)

    return render(request, 'document_list.html', {
        'docs': docs,
        'q': q,
        'department': department,
        'secret': secret,
        'urgency': urgency,
        'start_date': start_date,
        'end_date': end_date,
    })

def document_detail(request, pk):
    doc = get_object_or_404(Document, pk=pk)
    return render(request, 'document_detail.html', {'doc': doc})

def document_add(request):
    if request.method == "POST":
        form = DocumentForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('/')
    else:
        form = DocumentForm()
    return render(request, 'document_add.html', {'form': form})

def document_delete(request, pk):
    doc = get_object_or_404(Document, pk=pk)
    doc.delete()
    return redirect('/')

def document_edit(request, pk):
    doc = get_object_or_404(Document, pk=pk)
    if request.method == "POST":
        form = DocumentForm(request.POST, request.FILES, instance=doc)
        if form.is_valid():
            form.save()
            return redirect('/')
    else:
        form = DocumentForm(instance=doc)
    return render(request, 'document_edit.html', {'form': form})

def doc_list(request):
    q = request.GET.get('q', '')
    department = request.GET.get('department', '')
    secret = request.GET.get('secret', '')
    urgency = request.GET.get('urgency', '')

    docs = Document.objects.all()

    if q:
        docs = docs.filter(
            Q(doc_no__icontains=q) |
            Q(subject__icontains=q)
        )

    if department:
        docs = docs.filter(department=department)

    if secret:
        docs = docs.filter(secret_level=secret)

    if urgency:
        docs = docs.filter(urgency=urgency)

    departments = Document.objects.values_list(
        'department', flat=True
    ).distinct()

    context = {
        'docs': docs,
        'q': q,
        'department': department,
        'secret': secret,
        'urgency': urgency,
        'departments': departments
    }
    return render(request, 'doc_list.html', context)

def download_file(request, doc_no):
    try:
        doc = Document.objects.get(doc_no=doc_no)
    except Document.DoesNotExist:
        raise Http404("ไม่พบเอกสาร")

    if not doc.file:
        raise Http404("ไม่พบไฟล์")

    file_path = doc.file.path
    file_name = os.path.basename(file_path)

    return FileResponse(
        open(file_path, 'rb'),
        as_attachment=True,
        filename=file_name
    )
