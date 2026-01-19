from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from .models import Document
from .forms import DocumentForm

def home(request):
    q = request.GET.get('q', '')
    docs = Document.objects.filter(subject__icontains=q)
    return render(request, 'document_list.html', {'docs': docs, 'q': q})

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
