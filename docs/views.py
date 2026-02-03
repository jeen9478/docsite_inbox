from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from .forms import DocumentForm
import os
from django.http import FileResponse, Http404
from django.contrib.auth.decorators import login_required
from .models import Document, Signature, DocumentRoute, DocumentFlow, Notification
from django.shortcuts import render

@login_required
def document_list(request):
    documents = Document.objects.all()
    return render(request, 'document_list.html', {
        'documents': documents
    })

@login_required
def inbox(request):
    my_dept = request.user.profile.department

    routes = DocumentRoute.objects.filter(
        department=my_dept
    ).select_related('document')

    return render(request, 'inbox.html', {
        'routes': routes
    })

def send_to_director(request, doc_no):
    doc = get_object_or_404(Document, doc_no=doc_no)

    doc.status = 'waiting'
    doc.save()

    # แจ้งเตือนผอ.
    director = User.objects.get(username='director')

    Notification.objects.create(
        user=director,
        message=f'มีเอกสาร {doc.doc_no} รอพิจารณา'
    )

    return redirect('document_detail', doc_no=doc.doc_no)

def sign_document(request, doc_no):
    doc = get_object_or_404(Document, doc_no=doc_no)

    Signature.objects.create(
        document=doc,
        signer=request.user,
        signature_image=request.FILES['signature'],
        comment=request.POST.get('comment','')
    )

    doc.status = 'signed'
    doc.save()

    # แจ้งผู้สร้าง
    Notification.objects.create(
        user=doc.created_by,
        message=f'เอกสาร {doc.doc_no} ผอ.ลงนามแล้ว'
    )

    return redirect('document_detail', doc_no=doc.doc_no)

def forward_document(request, doc_no):
    doc = get_object_or_404(Document, doc_no=doc_no)
    to_dept = request.POST['department']

    DocumentFlow.objects.create(
        document=doc,
        from_department=doc.department,
        to_department=to_dept,
        sent_by=request.user,
        comment=request.POST.get('comment','')
    )

    DocumentRoute.objects.create(
        document=doc,
        department=to_dept
    )

    doc.status = 'forwarded'
    doc.save()

    # แจ้งคนในแผนกปลายทาง
    users = User.objects.filter(profile__department=to_dept)
    for u in users:
        Notification.objects.create(
            user=u,
            message=f'มีเอกสารเข้าใหม่ {doc.doc_no}'
        )

    return redirect('document_detail', doc_no=doc.doc_no)

def receive_document(request, route_id):
    route = get_object_or_404(DocumentRoute, id=route_id)
    route.received = True
    route.received_at = timezone.now()
    route.save()

# def home(request):
#     docs = Document.objects.all()

#     q = request.GET.get('q', '')
#     department = request.GET.get('department', '')
#     secret = request.GET.get('secret', '')
#     urgency = request.GET.get('urgency', '')
#     start_date = request.GET.get('start_date', '')
#     end_date = request.GET.get('end_date', '')

#     if q:
#         docs = docs.filter(subject__icontains=q) | docs.filter(doc_no__icontains=q)

#     if department:
#         docs = docs.filter(department=department)

#     if secret:
#         docs = docs.filter(secret_level=secret)

#     if urgency:
#         docs = docs.filter(urgency=urgency)

#     # กรองช่วงวันที่
#     if start_date:
#         docs = docs.filter(received_date__gte=start_date)

#     if end_date:
#         docs = docs.filter(received_date__lte=end_date)

#     return render(request, 'document_list.html', {
#         'docs': docs,
#         'q': q,
#         'department': department,
#         'secret': secret,
#         'urgency': urgency,
#         'start_date': start_date,
#         'end_date': end_date,
#     })

def document_detail(request, pk):
    doc = get_object_or_404(Document, pk=pk)
    return render(request, 'document_detail.html', {'doc': doc})

def document_add(request):
    print(">>> เข้า document_add แล้ว <<<")

    if request.method == "POST":
        form = DocumentForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('inbox_dashboard')
    else:
        form = DocumentForm()

    return render(request, 'document_add.html', {'form': form})

def document_delete(request, pk):
    doc = get_object_or_404(Document, pk=pk)
    doc.delete()
    return redirect('document_list')

def document_edit(request, pk):
    doc = get_object_or_404(Document, pk=pk)

    if request.method == "POST":
        form = DocumentForm(request.POST, request.FILES, instance=doc)
        if form.is_valid():
            form.save()
            return redirect('detail', pk=doc.pk)
    else:
        form = DocumentForm(instance=doc)

    return render(request, 'document_edit.html', {
        'form': form,
        'doc': doc,   # ✅ ต้องส่งตัวนี้
    })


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

from django.shortcuts import render
from .models import Document

def inbox_dashboard(request):
    documents = Document.objects.all().order_by('-created_at')

    total_docs = documents.count()
    accepted_docs = documents.filter(is_accepted=True).count()
    pending_docs = documents.filter(is_accepted=False).count()

    context = {
        'documents': documents,
        'total_docs': total_docs,
        'accepted_docs': accepted_docs,
        'pending_docs': pending_docs,
    }
    return render(request, 'inbox_dashboard.html', context)

def director_dashboard(request):
    return render(request, 'director_dashboard.html')
