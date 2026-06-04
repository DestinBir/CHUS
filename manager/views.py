from django.shortcuts import render, redirect, get_object_or_404
from django.utils.timezone import now
from datetime import date, datetime, timedelta
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from .models import Entry, Exit, RowEntry, RowExit
from .forms import *
from django.http import HttpResponse
from django.core.paginator import Paginator

from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm, inch
from reportlab.pdfgen import canvas
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib import colors


import json

User = get_user_model()

def number_to_month(n):
    months = [
        "Janvier", "Février", "Mars", "Avril", "Mai", "Juin",
        "Juillet", "Août", "Septembre", "Octobre", "Novembre", "Décembre"
    ]
    
    return months[n - 1]


@login_required(login_url="login")
def home(request):
    # Today's date
    today_date = date.today()

    # Calculate amounts for today
    today_entrees = Entry.objects.filter(created_at__date=today_date, status='Valide')
    today_total_entree_amount_usd = sum(entree.get_total_usd() for entree in today_entrees)
    today_total_entree_amount_cdf = sum(entree.get_total_cdf() for entree in today_entrees)

    today_sorties = Exit.objects.filter(created_at__date=today_date, status='Valide')
    today_total_sortie_amount_usd = sum(sortie.get_total_usd() for sortie in today_sorties)
    today_total_sortie_amount_cdf = sum(sortie.get_total_cdf() for sortie in today_sorties)

    # Calculate amounts for yesterday
    yesterday_date = today_date - timedelta(days=1)
    yesterday_entrees = Entry.objects.filter(created_at__date=yesterday_date, status='Valide')
    yesterday_total_entree_amount_usd = sum(entree.get_total_usd() for entree in yesterday_entrees)
    yesterday_total_entree_amount_cdf = sum(entree.get_total_cdf() for entree in yesterday_entrees)

    yesterday_sorties = Exit.objects.filter(created_at__date=yesterday_date, status='Valide')
    yesterday_total_sortie_amount_usd = sum(sortie.get_total_usd() for sortie in yesterday_sorties)
    yesterday_total_sortie_amount_cdf = sum(sortie.get_total_cdf() for sortie in yesterday_sorties)

    # Calculate amounts for this month
    this_month = today_date.month
    this_month_entrees = Entry.objects.filter(created_at__month=this_month, status='Valide')
    this_month_total_entree_amount_usd = sum(entree.get_total_usd() for entree in this_month_entrees)
    this_month_total_entree_amount_cdf = sum(entree.get_total_cdf() for entree in this_month_entrees)

    this_month_sorties = Exit.objects.filter(created_at__month=this_month, status='Valide')
    this_month_total_sortie_amount_usd = sum(sortie.get_total_usd() for sortie in this_month_sorties)
    this_month_total_sortie_amount_cdf = sum(sortie.get_total_cdf() for sortie in this_month_sorties)

    # Calculate amounts for last month
    last_month = (today_date - timedelta(days=30)).month
    last_month_entrees = Entry.objects.filter(created_at__month=last_month, status='Valide')
    last_month_total_entree_amount_usd = sum(entree.get_total_usd() for entree in last_month_entrees)
    last_month_total_entree_amount_cdf = sum(entree.get_total_cdf() for entree in last_month_entrees)

    last_month_sorties = Exit.objects.filter(created_at__month=last_month, status='Valide')
    last_month_total_sortie_amount_usd = sum(sortie.get_total_usd() for sortie in last_month_sorties)
    last_month_total_sortie_amount_cdf = sum(sortie.get_total_cdf() for sortie in last_month_sorties)

    # Calculate amounts for this week
    this_week = today_date.isocalendar()[1]
    this_week_entrees = Entry.objects.filter(created_at__week=this_week, status='Valide')
    this_week_total_entree_amount_usd = sum(entree.get_total_usd() for entree in this_week_entrees)
    this_week_total_entree_amount_cdf = sum(entree.get_total_cdf() for entree in this_week_entrees)

    this_week_sorties = Exit.objects.filter(created_at__week=this_week, status='Valide')
    this_week_total_sortie_amount_usd = sum(sortie.get_total_usd() for sortie in this_week_sorties)
    this_week_total_sortie_amount_cdf = sum(sortie.get_total_cdf() for sortie in this_week_sorties)

    # Calculate amounts for last week
    last_week = this_week - 1
    last_week_entrees = Entry.objects.filter(created_at__week=last_week, status='Valide')
    last_week_total_entree_amount_usd = sum(entree.get_total_usd() for entree in last_week_entrees)
    last_week_total_entree_amount_cdf = sum(entree.get_total_cdf() for entree in last_week_entrees)

    last_week_sorties = Exit.objects.filter(created_at__week=last_week, status='Valide')
    last_week_total_sortie_amount_usd = sum(sortie.get_total_usd() for sortie in last_week_sorties)
    last_week_total_sortie_amount_cdf = sum(sortie.get_total_cdf() for sortie in last_week_sorties)

    # Calculate overall amounts
    valid_entries = Entry.objects.filter(status='Valide').filter(created_at__year=today_date.year)
    valid_exits = Exit.objects.filter(status='Valide').filter(created_at__year=today_date.year)
    all_entrees_amount_usd = sum(entree.get_total_usd() for entree in valid_entries)
    all_entrees_amount_cdf = sum(entree.get_total_cdf() for entree in valid_entries)
    all_sorties_amount_usd = sum(sortie.get_total_usd() for sortie in valid_exits)
    all_sorties_amount_cdf = sum(sortie.get_total_cdf() for sortie in valid_exits)

    # Calculate overall benefit
    benefice_usd = this_week_total_entree_amount_usd - this_week_total_sortie_amount_usd
    benefice_cdf = this_week_total_entree_amount_cdf - this_week_total_sortie_amount_cdf

    # Get pending entries and exits
    sorties_en_attente = Exit.objects.filter(status='En attente').count()
    entrees_en_attente = Entry.objects.filter(status='En attente').count()

    # Calculate daily differences
    if today_total_entree_amount_usd >= yesterday_total_entree_amount_usd:
        daily_difference_usd = today_total_entree_amount_usd - yesterday_total_entree_amount_usd
    else:
        daily_difference_usd = yesterday_total_entree_amount_usd - today_total_entree_amount_usd
    
    if today_total_entree_amount_cdf >= yesterday_total_entree_amount_cdf:
        daily_difference_cdf = today_total_entree_amount_cdf - yesterday_total_entree_amount_cdf
    else:
        daily_difference_cdf = yesterday_total_entree_amount_cdf - today_total_entree_amount_cdf

    # Calculate monthly differences
    if this_month_total_entree_amount_usd >= last_month_total_entree_amount_usd:
        monthly_difference_usd = this_month_total_entree_amount_usd - last_month_total_entree_amount_usd
    else:
        monthly_difference_usd = last_month_total_entree_amount_usd - this_month_total_entree_amount_usd
    
    if this_month_total_entree_amount_cdf >= last_month_total_entree_amount_cdf:
        monthly_difference_cdf = this_month_total_entree_amount_cdf - last_month_total_entree_amount_cdf
    else:
        monthly_difference_cdf = last_month_total_entree_amount_cdf - this_month_total_entree_amount_cdf
    
    if today_total_sortie_amount_usd >= yesterday_total_sortie_amount_usd:
        daily_difference_sortie_usd = today_total_sortie_amount_usd - yesterday_total_sortie_amount_usd
    else:
        daily_difference_sortie_usd = yesterday_total_sortie_amount_usd - today_total_sortie_amount_usd
    
    if today_total_sortie_amount_cdf >= yesterday_total_sortie_amount_cdf:
        daily_difference_sortie_cdf = today_total_sortie_amount_cdf - yesterday_total_sortie_amount_cdf
    else:
        daily_difference_sortie_cdf = yesterday_total_sortie_amount_cdf - today_total_sortie_amount_cdf
    
    if this_month_total_sortie_amount_usd >= last_month_total_sortie_amount_usd:
        monthly_difference_sortie_usd = this_month_total_sortie_amount_usd - last_month_total_sortie_amount_usd
    else:
        monthly_difference_sortie_usd = last_month_total_sortie_amount_usd - this_month_total_sortie_amount_usd
    
    if this_month_total_sortie_amount_cdf >= last_month_total_sortie_amount_cdf:
        monthly_difference_sortie_cdf = this_month_total_sortie_amount_cdf - last_month_total_sortie_amount_cdf
    else:
        monthly_difference_sortie_cdf = last_month_total_sortie_amount_cdf - this_month_total_sortie_amount_cdf

    # Calculate weekly differences
    if this_week_total_entree_amount_usd >= last_week_total_entree_amount_usd:
        weekly_difference_usd = this_week_total_entree_amount_usd - last_week_total_entree_amount_usd
    else:
        weekly_difference_usd = last_week_total_entree_amount_usd - this_week_total_entree_amount_usd
    
    if this_week_total_entree_amount_cdf >= last_week_total_entree_amount_cdf:
        weekly_difference_cdf = this_week_total_entree_amount_cdf - last_week_total_entree_amount_cdf
    else:
        weekly_difference_cdf = last_week_total_entree_amount_cdf - this_week_total_entree_amount_cdf
    
    if today_total_sortie_amount_usd >= yesterday_total_sortie_amount_usd:
        daily_difference_sortie_usd = today_total_sortie_amount_usd - yesterday_total_sortie_amount_usd
    else:
        daily_difference_sortie_usd = yesterday_total_sortie_amount_usd - today_total_sortie_amount_usd
    
    if today_total_sortie_amount_cdf >= yesterday_total_sortie_amount_cdf:
        daily_difference_sortie_cdf = today_total_sortie_amount_cdf - yesterday_total_sortie_amount_cdf
    else:
        daily_difference_sortie_cdf = yesterday_total_sortie_amount_cdf - today_total_sortie_amount_cdf
    
    if this_week_total_sortie_amount_usd >= last_week_total_sortie_amount_usd:
        weekly_difference_sortie_usd = this_week_total_sortie_amount_usd - last_week_total_sortie_amount_usd
    else:
        weekly_difference_sortie_usd = last_week_total_sortie_amount_usd - this_week_total_sortie_amount_usd
    
    if this_week_total_sortie_amount_cdf >= last_week_total_sortie_amount_cdf:
        weekly_difference_sortie_cdf = this_week_total_sortie_amount_cdf - last_week_total_sortie_amount_cdf
    else:
        weekly_difference_sortie_cdf = last_week_total_sortie_amount_cdf - this_week_total_sortie_amount_cdf

    context = {
        'today_total_entree_amount_usd': today_total_entree_amount_usd,
        'today_total_entree_amount_cdf': today_total_entree_amount_cdf,
        'today_total_sortie_amount_usd': today_total_sortie_amount_usd,
        'today_total_sortie_amount_cdf': today_total_sortie_amount_cdf,
        'yesterday_total_entree_amount_usd': yesterday_total_entree_amount_usd,
        'yesterday_total_entree_amount_cdf': yesterday_total_entree_amount_cdf,
        'yesterday_total_sortie_amount_usd': yesterday_total_sortie_amount_usd,
        'yesterday_total_sortie_amount_cdf': yesterday_total_sortie_amount_cdf,
        'this_month_total_entree_amount_usd': this_month_total_entree_amount_usd,
        'this_month_total_entree_amount_cdf': this_month_total_entree_amount_cdf,
        'this_month_total_sortie_amount_usd': this_month_total_sortie_amount_usd,
        'this_month_total_sortie_amount_cdf': this_month_total_sortie_amount_cdf,
        'last_month_total_entree_amount_usd': last_month_total_entree_amount_usd,
        'last_month_total_entree_amount_cdf': last_month_total_entree_amount_cdf,
        'last_month_total_sortie_amount_usd': last_month_total_sortie_amount_usd,
        'last_month_total_sortie_amount_cdf': last_month_total_sortie_amount_cdf,
        'this_week_total_entree_amount_usd': this_week_total_entree_amount_usd,
        'this_week_total_entree_amount_cdf': this_week_total_entree_amount_cdf,
        'this_week_total_sortie_amount_usd': this_week_total_sortie_amount_usd,
        'this_week_total_sortie_amount_cdf': this_week_total_sortie_amount_cdf,
        'last_week_total_entree_amount_usd': last_week_total_entree_amount_usd,
        'last_week_total_entree_amount_cdf': last_week_total_entree_amount_cdf,
        'last_week_total_sortie_amount_usd': last_week_total_sortie_amount_usd,
        'last_week_total_sortie_amount_cdf': last_week_total_sortie_amount_cdf,
        'all_entrees_amount_usd': all_entrees_amount_usd,
        'all_entrees_amount_cdf': all_entrees_amount_cdf,
        'all_sorties_amount_usd': all_sorties_amount_usd,
        'all_sorties_amount_cdf': all_sorties_amount_cdf,
        'benefice_usd': benefice_usd,
        'benefice_cdf': benefice_cdf,
        'sorties_en_attente': sorties_en_attente,
        'entrees_en_attente': entrees_en_attente,
        'daily_difference_usd': daily_difference_usd,
        'daily_difference_cdf': daily_difference_cdf,
        'daily_difference_sortie_usd': daily_difference_sortie_usd,
        'daily_difference_sortie_cdf': daily_difference_sortie_cdf,
        'monthly_difference_usd': monthly_difference_usd,
        'monthly_difference_cdf': monthly_difference_cdf,
        'monthly_difference_sortie_usd': monthly_difference_sortie_usd,
        'monthly_difference_sortie_cdf': monthly_difference_sortie_cdf,
        'weekly_difference_usd': weekly_difference_usd,
        'weekly_difference_cdf': weekly_difference_cdf,
        'weekly_difference_sortie_usd': weekly_difference_sortie_usd,
        'weekly_difference_sortie_cdf': weekly_difference_sortie_cdf
    }

    return render(request, 'church/home.html', context)




def all_entries(request):
    title = "Entrées"
    entry_list = Entry.objects.order_by('-created_at')
    paginator = Paginator(entry_list, 10)  # Afficher 10 entrées par page

    page_number = request.GET.get('page')
    entries = paginator.get_page(page_number)

    context = {'entries': entries, 'title': title}
    return render(request, 'church/list.html', context)

def all_pending_entry(request):
    title = "Entrées en Attente"
    pending_exit_list = Entry.objects.order_by('-created_at').filter(status='En attente')
    paginator = Paginator(pending_exit_list, 10)  # Afficher 10 sorties en attente par page

    page_number = request.GET.get('page')
    pending_exits = paginator.get_page(page_number)

    context = {'entries': pending_exits, 'title': title}
    return render(request, 'church/list.html', context)

def one_entry(request, id):
    title = "Entrée"
    entry = get_object_or_404(Entry, id=id)
    entryrows = RowEntry.objects.filter(entry=entry)
    context = {'entry': entry, 'entryrows': entryrows, 'title': title}
    return render(request, 'church/list.html', context)

@login_required(login_url="login")
def validate_entry(request, id):
    entry = get_object_or_404(Entry, id=id)
    entry.valider()
    return redirect('all_entries')

@login_required(login_url="login")
def delete_entry(request, id):
    entry = get_object_or_404(Entry, id=id)
    entry.delete()
    return redirect('all_entries')

@login_required(login_url="login")
def reject_entry(request, id):
    entry = get_object_or_404(Entry, id=id)
    entry.rejeter()
    return redirect('all_entries')

#######################################################

def all_exits(request):
    title = "Sorties"
    exit_list = Exit.objects.order_by('-created_at')
    paginator = Paginator(exit_list, 10)  # Afficher 10 sorties par page

    page_number = request.GET.get('page')
    exits = paginator.get_page(page_number)

    context = {'exits': exits, 'title': title}
    return render(request, 'church/list.html', context)

def all_pending_exits(request):
    title = "Sorties en Attente"
    pending_exit_list = Exit.objects.order_by('-created_at').filter(status='En attente')
    paginator = Paginator(pending_exit_list, 10)  # Afficher 10 sorties en attente par page

    page_number = request.GET.get('page')
    pending_exits = paginator.get_page(page_number)

    context = {'exits': pending_exits, 'title': title}
    return render(request, 'church/list.html', context)


def one_exit(request, id):
    title = "Sortie"
    exit = get_object_or_404(Exit, id=id)
    exitrows = RowExit.objects.filter(exit=exit)
    context = {'exit': exit, 'exitrows': exitrows, 'title': title}
    return render(request, 'church/list.html', context)

@login_required(login_url="login")
def validate_exit(request, id):
    exit = get_object_or_404(Exit, id=id)
    exit.valider()
    return redirect('all_exits')

@login_required(login_url="login")
def delete_exit(request, id):
    exit = get_object_or_404(Exit, id=id)
    exit.delete()
    return redirect('all_exits')

@login_required(login_url="login")
def reject_exit(request, id):
    exit = get_object_or_404(Exit, id=id)
    exit.rejeter()
    return redirect('all_exits')

@login_required(login_url="login")
def exits_type(request, type):
    exits = Exit.objects.filter(type=type)
    title_1 = f"Sorties de type {type}"
    title = 'Sorties_Type'
    total_amount_usd = sum(exit.get_total_usd() for exit in exits)
    total_amount_cdf = sum(exit.get_total_cdf() for exit in exits)
    
    context = {
        'exits': exits,
        'title': title,
        'title_1': title_1,
        'total_amount_usd': total_amount_usd,
        'total_amount_cdf': total_amount_cdf
    }
    
    return render(request, 'church/list.html', context)


############################################################

@login_required(login_url="login")
def create_entry(request):
    title = 'Enregistrer une entrée'
    if request.method == 'POST':
        entry_form = EntryForm(request.POST)
        if entry_form.is_valid():
            entry = entry_form.save(commit=False)
            entry.operator = request.user
            entry.save()

            # Gestion des lignes d'entrée
            row_entries_data = request.POST.get('bill_rows')
            row_entries = json.loads(row_entries_data)          
            for row_entry in row_entries:
                RowEntry.objects.create(
                    entry=entry,
                    type=row_entry['type'],
                    devise=row_entry['devise'],
                    montant=row_entry['montant']
                )
            return redirect('one_entry', id=entry.id)
    else:
        entry_form = EntryForm()
    
    return render(request, 'church/create.html', {'entry_form': entry_form, 'title': title})

@login_required(login_url="login")
def create_exit(request):
    title = 'Enregistrer une sortie'
    if request.method == 'POST':
        exit_form = ExitForm(request.POST)
        if exit_form.is_valid():
            exit = exit_form.save(commit=False)
            exit.operator = request.user
            exit.save()

            # Gestion des lignes de sortie
            row_exits_data = request.POST.get('bill_rows')
            row_exits = json.loads(row_exits_data)
            for row_exit in row_exits:
                RowExit.objects.create(
                    exit=exit,
                    type=row_exit['type'],
                    devise=row_exit['devise'],
                    montant=row_exit['montant']
                )
            return redirect('one_exit', id=exit.id)
    else:
        exit_form = ExitForm()
    
    return render(request, 'church/create.html', {'exit_form': exit_form, 'title': title})

#########################################

@login_required(login_url="login")
def generate_entry_pdf(request, id):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)

    logo_path = 'static/img/logo.jpg'  # Ensure this path is correct
    logo = Image(logo_path, width=2*inch, height=1*inch)
    logo.hAlign = 'CENTER'
    
    
    # Custom styles for larger text
    style_title = ParagraphStyle(name='Title', fontSize=24, leading=22, alignment=1, spaceAfter=12, textColor=colors.Color(250/255.0, 143/255.0, 2/255.0))
    style_title_1 = ParagraphStyle(name='Title', fontSize=24, leading=22, alignment=1, spaceAfter=12, textColor=colors.black)
    style_subtitle = ParagraphStyle(name='Subtitle', fontSize=10, leading=20, alignment=1, spaceAfter=12, textColor=colors.purple)
    style_heading = ParagraphStyle(name='Heading', fontSize=14, leading=18, spaceAfter=12, textColor=colors.black)
    style_normal = ParagraphStyle(name='Normal', fontSize=12, leading=14, spaceAfter=12, textColor=colors.black)
    
    content = []

    # Fetch the entry object
    entry = Entry.objects.get(pk=id)

    # Title and header information
    content.append(logo)
    content.append(Paragraph('<strong>CEF Pain de Vie</strong>', style_title))
    content.append(Paragraph('20 Avenue P.E. Lumumba | Labotte, Bukavu, DRC', style_subtitle))
    content.append(Spacer(1, 3))
    content.append(Paragraph('<strong>Entrée</strong>', style_title_1))
    content.append(Spacer(1, 3))
    content.append(Paragraph(f'<strong>Date:</strong> {entry.created_at.date()}', style_heading))
    content.append(Paragraph(f'<strong>Opérateur:</strong> {entry.operator}', style_heading))
    content.append(Paragraph(f'<strong>Statut:</strong> {entry.status}', style_heading))
    content.append(Paragraph(f'<strong>Description:</strong> {entry.description}', style_heading))
    content.append(Spacer(1, 12))

    # Table header
    data = [['Type', 'Montant', 'Devise']]
    
    # Fetch and add the row entries
    for row in entry.rowentry_set.all():
        data.append([row.type[:20], str(row.montant), row.devise])
    
    # Table style
    table_style = TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.Color(250/255.0, 143/255.0, 2/255.0)),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 14),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.white),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 12)
    ])

    # Create the table with full width
    entry_table = Table(data, colWidths='*')
    entry_table.setStyle(table_style)
    content.append(entry_table)

    # Totals
    content.append(Spacer(1, 12))
    content.append(Paragraph(f'<strong>Total USD:</strong> {entry.get_total_usd()} USD', style_heading))
    content.append(Paragraph(f'<strong>Total CDF:</strong> {entry.get_total_cdf()} CDF', style_heading))

    content.append(Spacer(1, 12))
    content.append(Paragraph('<para align=center>Que Dieu vous bénisse !</para>', style_normal))

    # Spacer to push the signatures to the bottom
    content.append(Spacer(1, 60))

    # Signatures
    signatures = [
        ['Emetteur/Département', '', 'Finances', '', 'Pasteur en charge des finances'],
        ['', '', '', '', ''],
        ['', '', '', '', '']
    ]
    
    signature_table = Table(signatures, colWidths=[150, 30, 150, 30, 200])
    signature_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 18)
    ]))
    content.append(signature_table)

    doc.build(content)

    pdf_content = buffer.getvalue()
    buffer.close()

    response = HttpResponse(pdf_content, content_type='application/pdf')
    response['Content-Disposition'] = 'inline; filename="entry.pdf"'
    return response

def generate_exit_pdf(request, id):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)

    logo_path = 'static/img/logo.jpg'  # Ensure this path is correct
    logo = Image(logo_path, width=2*inch, height=1*inch)
    logo.hAlign = 'CENTER'
    
    
    # Custom styles for larger text
    style_title = ParagraphStyle(name='Title', fontSize=24, leading=22, alignment=1, spaceAfter=12, textColor=colors.Color(250/255.0, 143/255.0, 2/255.0))
    style_title_1 = ParagraphStyle(name='Title1', fontSize=20, leading=22, alignment=1, spaceAfter=12, textColor=colors.black)
    style_subtitle = ParagraphStyle(name='Subtitle', fontSize=10, leading=20, alignment=1, spaceAfter=12, textColor=colors.purple)
    style_heading = ParagraphStyle(name='Heading', fontSize=14, leading=18, spaceAfter=12, textColor=colors.black)
    style_normal = ParagraphStyle(name='Normal', fontSize=12, leading=14, spaceAfter=12, textColor=colors.black)
    
    content = []

    # Fetch the exit object
    exit_entry = Exit.objects.get(pk=id)

    # Title and header information
    content.append(logo)
    content.append(Paragraph('<strong>CEF Pain de Vie</strong>', style_title))
    content.append(Paragraph('20 Avenue P.E. Lumumba | Labotte, Bukavu, DRC', style_subtitle))
    content.append(Spacer(1, 3))
    content.append(Paragraph('<strong>Sortie</strong>', style_title_1))
    content.append(Spacer(1, 3))
    content.append(Paragraph(f'<strong>Date:</strong> {exit_entry.created_at.date()}', style_heading))
    content.append(Paragraph(f'<strong>Opérateur:</strong> {exit_entry.operator}', style_heading))
    content.append(Paragraph(f'<strong>Statut:</strong> {exit_entry.status}', style_heading))
    content.append(Paragraph(f'<strong>Description:</strong> {exit_entry.description}', style_heading))
    content.append(Spacer(1, 12))

    # Table header
    data = [['Type', 'Montant', 'Devise']]
    
    # Fetch and add the row entries
    for row in exit_entry.rowexit_set.all():
        data.append([row.type[:20], str(row.montant), row.devise])
    
    # Table style
    table_style = TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.Color(250/255.0, 143/255.0, 2/255.0)),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 14),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.white),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 12)
    ])

    # Create the table with full width
    exit_table = Table(data, colWidths='*')
    exit_table.setStyle(table_style)
    content.append(exit_table)

    # Totals
    content.append(Spacer(1, 12))
    content.append(Paragraph(f'<strong>Total USD:</strong> {exit_entry.get_total_usd()} USD', style_heading))
    content.append(Paragraph(f'<strong>Total CDF:</strong> {exit_entry.get_total_cdf()} CDF', style_heading))

    content.append(Spacer(1, 12))
    content.append(Paragraph('<para align=center>Que Dieu vous bénisse !</para>', style_normal))

    # Spacer to push the signatures to the bottom
    content.append(Spacer(1, 60))

    # Signatures
    signatures = [
        ['Emetteur/Département', '', 'Finances', '', 'Pasteur en charge des finances'],
        ['', '', '', '', ''],
        ['', '', '', '', '']
    ]
    
    signature_table = Table(signatures, colWidths=[150, 30, 150, 30, 200])
    signature_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 18)
    ]))
    content.append(signature_table)

    doc.build(content)

    pdf_content = buffer.getvalue()
    buffer.close()

    response = HttpResponse(pdf_content, content_type='application/pdf')
    response['Content-Disposition'] = 'inline; filename="exit.pdf"'
    return response

###############################################################

@login_required(login_url="login")
def daily_report(request):
    title = "Daily"
    query = request.GET.get('query')
    
    if query:
        date = datetime.strptime(query, '%Y-%m-%d').date()
    else:
        date = datetime.today().date()
    
    # Initialize dictionaries to store categorized totals
    exits = {}
    entries = {}
    
    # Fetch exits and entries based on date
    exits_qs = Exit.objects.filter(status='Valide', created_at__date=date)
    entries_qs = Entry.objects.filter(status='Valide', created_at__date=date)
    
    # Aggregate totals for exits
    for exit in exits_qs:
        rows = RowExit.objects.filter(exit=exit)
        for row in rows:
            if row.type not in exits:
                exits[row.type] = {'amount_usd': 0, 'amount_cdf': 0}
            if row.devise == 'USD':
                exits[row.type]['amount_usd'] += row.montant
            elif row.devise == 'CDF':
                exits[row.type]['amount_cdf'] += row.montant
    
    
    # Aggregate totals for entries
    for entry in entries_qs:
        rows = RowEntry.objects.filter(entry=entry)
        for row in rows:
            if row.type not in entries:
                entries[row.type] = {'amount_usd': 0, 'amount_cdf': 0}
            if row.devise == 'USD':
                entries[row.type]['amount_usd'] += row.montant
            elif row.devise == 'CDF':
                entries[row.type]['amount_cdf'] += row.montant
    
    
    # Calculate total amounts (optional, depending on your needs)
    exits_total_usd = sum(data['amount_usd'] for data in exits.values())
    exits_total_cdf = sum(data['amount_cdf'] for data in exits.values())
    entries_total_usd = sum(data['amount_usd'] for data in entries.values())
    entries_total_cdf = sum(data['amount_cdf'] for data in entries.values())
    
    context = {
        'title': title,
        'exits': exits,
        'entries': entries,
        'exits_total_usd': exits_total_usd,
        'exits_total_cdf': exits_total_cdf,
        'entries_total_usd': entries_total_usd,
        'entries_total_cdf': entries_total_cdf,
    }
    
    return render(request, 'church/list.html', context)

@login_required(login_url="login")
def monthly_report(request):
    title = "Monthly"
    query = request.GET.get('query')
    
    if query:
        # Convertir la requête en objet datetime
        try:
            date = datetime.strptime(query, '%Y-%m').date()
        except ValueError:
            # Gérer une erreur de format invalide si nécessaire
            date = datetime.today().date()
    else:
        date = datetime.today().date()
    
    # Initialize dictionaries to store categorized totals
    exits = {}
    entries = {}
    
    # Fetch exits and entries based on month and year
    exits_qs = Exit.objects.filter(status='Valide', created_at__year=date.year, created_at__month=date.month)
    entries_qs = Entry.objects.filter(status='Valide', created_at__year=date.year, created_at__month=date.month)
    
    # Aggregate totals for exits
    for exit in exits_qs:
        rows = RowExit.objects.filter(exit=exit)
        for row in rows:
            if row.type not in exits:
                exits[row.type] = {'amount_usd': 0, 'amount_cdf': 0}
            if row.devise == 'USD':
                exits[row.type]['amount_usd'] += row.montant
            elif row.devise == 'CDF':
                exits[row.type]['amount_cdf'] += row.montant
    
    # Aggregate totals for entries
    for entry in entries_qs:
        rows = RowEntry.objects.filter(entry=entry)
        for row in rows:
            if row.type not in entries:
                entries[row.type] = {'amount_usd': 0, 'amount_cdf': 0}
            if row.devise == 'USD':
                entries[row.type]['amount_usd'] += row.montant
            elif row.devise == 'CDF':
                entries[row.type]['amount_cdf'] += row.montant
    
    # Calculate total amounts (optional, depending on your needs)
    exits_total_usd = sum(data['amount_usd'] for data in exits.values())
    exits_total_cdf = sum(data['amount_cdf'] for data in exits.values())
    entries_total_usd = sum(data['amount_usd'] for data in entries.values())
    entries_total_cdf = sum(data['amount_cdf'] for data in entries.values())
    
    context = {
        'title': title,
        'month': number_to_month(date.month),
        'exits': exits,
        'entries': entries,
        'exits_total_usd': exits_total_usd,
        'exits_total_cdf': exits_total_cdf,
        'entries_total_usd': entries_total_usd,
        'entries_total_cdf': entries_total_cdf,
    }
    
    return render(request, 'church/list.html', context)

@login_required(login_url="login")
def weekly_report(request):
    title = "Weekly"
    query = request.GET.get('query')
    week_choices = []
    
    # Get current year and generate week choices for the year
    today = datetime.now()
    current_year = today.year
    current_week = today.isocalendar()[1]
    
    # Generate week choices from the current week to the first week of the year
    for week in range(current_week, 0, -1):
        week_start_date = datetime.strptime(f'{current_year}-W{week}-1', "%Y-W%W-%w").date()
        week_choices.append((week, week_start_date))
    
    if query:
        try:
            # Handle weekly query (ISO week format)
            if '-' in query and 'W' in query:
                year, week = query.split('-W')
                week_start_date = datetime.strptime(f'{year}-W{week}-1', "%Y-W%W-%w").date()
                week_end_date = week_start_date + timedelta(days=6)
                
                # Filter by the selected week
                exits_qs = Exit.objects.filter(status='Valide', created_at__date__range=[week_start_date, week_end_date])
                entries_qs = Entry.objects.filter(status='Valide', created_at__date__range=[week_start_date, week_end_date])
            else:
                raise ValueError("Format de date non pris en charge")
        except ValueError:
            # Handle invalid format error
            date = datetime.today().date()
            exits_qs = Exit.objects.filter(status='Valide', created_at__date=date)
            entries_qs = Entry.objects.filter(status='Valide', created_at__date=date)
    else:
        # Default to current week if no query
        start_date = today - timedelta(days=today.weekday())
        end_date = start_date + timedelta(days=6)
        exits_qs = Exit.objects.filter(status='Valide', created_at__date__range=[start_date, end_date])
        entries_qs = Entry.objects.filter(status='Valide', created_at__date__range=[start_date, end_date])
    
    # Initialize dictionaries to store categorized totals
    exits = {}
    entries = {}
    
    # Aggregate totals for exits
    for exit in exits_qs:
        rows = RowExit.objects.filter(exit=exit)
        for row in rows:
            if row.type not in exits:
                exits[row.type] = {'amount_usd': 0, 'amount_cdf': 0}
            if row.devise == 'USD':
                exits[row.type]['amount_usd'] += row.montant
            elif row.devise == 'CDF':
                exits[row.type]['amount_cdf'] += row.montant
    
    # Aggregate totals for entries
    for entry in entries_qs:
        rows = RowEntry.objects.filter(entry=entry)
        for row in rows:
            if row.type not in entries:
                entries[row.type] = {'amount_usd': 0, 'amount_cdf': 0}
            if row.devise == 'USD':
                entries[row.type]['amount_usd'] += row.montant
            elif row.devise == 'CDF':
                entries[row.type]['amount_cdf'] += row.montant
    
    # Calculate total amounts (optional, depending on your needs)
    exits_total_usd = sum(data['amount_usd'] for data in exits.values())
    exits_total_cdf = sum(data['amount_cdf'] for data in exits.values())
    entries_total_usd = sum(data['amount_usd'] for data in entries.values())
    entries_total_cdf = sum(data['amount_cdf'] for data in entries.values())
    
    context = {
        'title': title,
        'week_choices': week_choices,
        'query': query,
        'exits': exits,
        'entries': entries,
        'exits_total_usd': exits_total_usd,
        'exits_total_cdf': exits_total_cdf,
        'entries_total_usd': entries_total_usd,
        'entries_total_cdf': entries_total_cdf,
    }
    
    return render(request, 'church/list.html', context)

def annual_report(request):
    title = "Annual"
    query = request.GET.get('query')
    
    # Initialize dictionaries to store categorized totals
    exits = {}
    entries = {}
    
    if query:
        try:
            # Handle year query (format YYYY)
            year = int(query)
        except ValueError:
            # Default to current year if query is invalid
            year = datetime.now().year
    else:
        # Default to current year if no query
        year = datetime.now().year
    
    # Filter exits and entries by the specified year
    exits_qs = Exit.objects.filter(status='Valide', created_at__year=year)
    entries_qs = Entry.objects.filter(status='Valide', created_at__year=year)
    
    # Aggregate totals for exits
    for exit in exits_qs:
        rows = RowExit.objects.filter(exit=exit)
        for row in rows:
            if row.type not in exits:
                exits[row.type] = {'amount_usd': 0, 'amount_cdf': 0}
            if row.devise == 'USD':
                exits[row.type]['amount_usd'] += row.montant
            elif row.devise == 'CDF':
                exits[row.type]['amount_cdf'] += row.montant
    
    # Aggregate totals for entries
    for entry in entries_qs:
        rows = RowEntry.objects.filter(entry=entry)
        for row in rows:
            if row.type not in entries:
                entries[row.type] = {'amount_usd': 0, 'amount_cdf': 0}
            if row.devise == 'USD':
                entries[row.type]['amount_usd'] += row.montant
            elif row.devise == 'CDF':
                entries[row.type]['amount_cdf'] += row.montant
    
    # Calculate total amounts
    exits_total_usd = sum(data['amount_usd'] for data in exits.values())
    exits_total_cdf = sum(data['amount_cdf'] for data in exits.values())
    entries_total_usd = sum(data['amount_usd'] for data in entries.values())
    entries_total_cdf = sum(data['amount_cdf'] for data in entries.values())
    
    context = {
        'title': title,
        'query': query,
        'year': year,
        'exits': exits,
        'entries': entries,
        'exits_total_usd': exits_total_usd,
        'exits_total_cdf': exits_total_cdf,
        'entries_total_usd': entries_total_usd,
        'entries_total_cdf': entries_total_cdf,
    }
    
    return render(request, 'church/list.html', context)

def reports(request):
    title = "Rapports"
    context = {'title': title}
    return render(request, 'church/rapports.html', context)

def generate_annual_report_pdf(request):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)

    logo_path = 'static/img/logo.jpg'  # Ensure this path is correct
    logo = Image(logo_path, width=2*inch, height=1*inch)
    logo.hAlign = 'CENTER'
    

    # Custom styles
    style_title = ParagraphStyle(name='Title', fontSize=24, leading=22, alignment=1, spaceAfter=12, textColor=colors.Color(250/255.0, 143/255.0, 2/255.0))
    style_title_1 = ParagraphStyle(name='Title1', fontSize=20, leading=22, alignment=1, spaceAfter=12, textColor=colors.black)
    style_title_2 = ParagraphStyle(name='Title2', fontSize=18, leading=22, alignment=1, spaceAfter=12, textColor=colors.black)
    style_subtitle = ParagraphStyle(name='Subtitle', fontSize=10, leading=20, alignment=1, spaceAfter=12, textColor=colors.purple)
    style_heading = ParagraphStyle(name='Heading', fontSize=14, leading=18, spaceAfter=12, textColor=colors.black)
    style_normal = ParagraphStyle(name='Normal', fontSize=12, leading=14, spaceAfter=12, textColor=colors.black)
    
    content = []

    # Handle the year query
    query = request.GET.get('query')
    if query:
        try:
            year = int(query)
        except ValueError:
            year = datetime.now().year
    else:
        year = datetime.now().year

    # Fetch the data for the year
    exits_qs = Exit.objects.filter(status='Valide', created_at__year=year)
    entries_qs = Entry.objects.filter(status='Valide', created_at__year=year)

    # Title and header information
    content.append(logo)
    content.append(Paragraph('<strong>CEF Pain de Vie</strong>', style_title))
    content.append(Paragraph('20 Avenue P.E. Lumumba | Labotte, Bukavu, DRC', style_subtitle))
    content.append(Spacer(1, 3))
    content.append(Paragraph('<strong>Rapport Annuel</strong>', style_title_1))
    content.append(Spacer(1, 3))
    content.append(Paragraph(f'<strong>Année:</strong> {year}', style_heading))
    content.append(Spacer(1, 12))
    content.append(Paragraph('Sortie', style_title_2))

    # Prepare data for exits table
    exit_data = [['Type', 'Montant USD', 'Montant CDF']]
    for exit in exits_qs:
        rows = RowExit.objects.filter(exit=exit)
        for row in rows:
            exit_data.append([row.type[:20], str(row.montant) if row.devise == 'USD' else '', str(row.montant) if row.devise == 'CDF' else ''])

    # Table style
    table_style = TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.Color(250/255.0, 143/255.0, 2/255.0)),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 14),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.white),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 12)
    ])

    # Create the table for exits
    exit_table = Table(exit_data, colWidths='*')
    exit_table.setStyle(table_style)
    content.append(exit_table)

    # Totals for exits
    exits_total_usd = sum(row.montant for exit in exits_qs for row in RowExit.objects.filter(exit=exit, devise='USD'))
    exits_total_cdf = sum(row.montant for exit in exits_qs for row in RowExit.objects.filter(exit=exit, devise='CDF'))
    content.append(Spacer(1, 12))
    content.append(Paragraph(f'<strong>Total USD:</strong> {exits_total_usd} USD', style_heading))
    content.append(Paragraph(f'<strong>Total CDF:</strong> {exits_total_cdf} CDF', style_heading))
    
    content.append(Spacer(1, 12))
    content.append(Paragraph('Entrées', style_title_2))
    # Prepare data for entries table
    entry_data = [['Type', 'Montant USD', 'Montant CDF']]
    for entry in entries_qs:
        rows = RowEntry.objects.filter(entry=entry)
        for row in rows:
            entry_data.append([row.type[:20], str(row.montant) if row.devise == 'USD' else '', str(row.montant) if row.devise == 'CDF' else ''])

    # Create the table for entries
    entry_table = Table(entry_data, colWidths='*')
    entry_table.setStyle(table_style)
    content.append(entry_table)

    # Totals for entries
    entries_total_usd = sum(row.montant for entry in entries_qs for row in RowEntry.objects.filter(entry=entry, devise='USD'))
    entries_total_cdf = sum(row.montant for entry in entries_qs for row in RowEntry.objects.filter(entry=entry, devise='CDF'))
    content.append(Spacer(1, 12))
    content.append(Paragraph(f'<strong>Total USD:</strong> {entries_total_usd} USD', style_heading))
    content.append(Paragraph(f'<strong>Total CDF:</strong> {entries_total_cdf} CDF', style_heading))

    content.append(Spacer(1, 12))
    content.append(Paragraph('<para align=center>Que Dieu vous bénisse !</para>', style_normal))

    content.append(Spacer(1, 10))

    # Signatures
    signatures = [
        ['Emetteur/Département', '', 'Finances', '', 'Pasteur en charge des finances'],
        ['', '', '', '', ''],
        ['', '', '', '', '']
    ]
    
    signature_table = Table(signatures, colWidths=[150, 30, 150, 30, 200])
    signature_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 18)
    ]))
    content.append(signature_table)
    
    doc.build(content)

    pdf_content = buffer.getvalue()
    buffer.close()

    response = HttpResponse(pdf_content, content_type='application/pdf')
    response['Content-Disposition'] = f'inline; filename="annual_report_{year}.pdf"'
    return response

def generate_monthly_report_pdf(request):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)

    logo_path = 'static/img/logo.jpg'  # Ensure this path is correct
    logo = Image(logo_path, width=2*inch, height=1*inch)  # Adjust size as needed
    logo.hAlign = 'CENTER'
    

    # Custom styles
    style_title = ParagraphStyle(name='Title', fontSize=24, leading=22, alignment=1, spaceAfter=12, textColor=colors.Color(250/255.0, 143/255.0, 2/255.0))
    style_title_1 = ParagraphStyle(name='Title1', fontSize=20, leading=22, alignment=1, spaceAfter=12, textColor=colors.black)
    style_title_2 = ParagraphStyle(name='Title2', fontSize=18, leading=22, alignment=1, spaceAfter=12, textColor=colors.black)
    style_subtitle = ParagraphStyle(name='Subtitle', fontSize=10, leading=20, alignment=1, spaceAfter=12, textColor=colors.purple)
    style_heading = ParagraphStyle(name='Heading', fontSize=14, leading=18, spaceAfter=12, textColor=colors.black)
    style_normal = ParagraphStyle(name='Normal', fontSize=12, leading=14, spaceAfter=12, textColor=colors.black)
    
    content = []

    # Handle the month query
    query = request.GET.get('query')
    if query:
        try:
            month = datetime.strptime(query, '%Y-%m')
        except ValueError:
            month = datetime.now()
    else:
        month = datetime.now()

    # Fetch the data for the month
    exits_qs = Exit.objects.filter(status='Valide', created_at__year=month.year, created_at__month=month.month)
    entries_qs = Entry.objects.filter(status='Valide', created_at__year=month.year, created_at__month=month.month)

    # Title and header information
    content.append(logo)
    content.append(Paragraph('<strong>CEF Pain de Vie</strong>', style_title))
    content.append(Paragraph('20 Avenue P.E. Lumumba | Labotte, Bukavu, DRC', style_subtitle))
    content.append(Spacer(1, 3))
    content.append(Paragraph('<strong>Rapport Mensuel</strong>', style_title_1))
    content.append(Spacer(1, 3))
    content.append(Paragraph(f'<strong>Mois:</strong> {month.strftime("%B %Y")}', style_heading))
    content.append(Spacer(1, 12))
    content.append(Paragraph('Entrées', style_title_2))

    # Prepare data for exits table
    exit_data = [['Type', 'Montant USD', 'Montant CDF']]
    for exit in exits_qs:
        rows = RowExit.objects.filter(exit=exit)
        for row in rows:
            exit_data.append([row.type[:20], str(row.montant) if row.devise == 'USD' else '', str(row.montant) if row.devise == 'CDF' else ''])

    # Table style
    table_style = TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.Color(250/255.0, 143/255.0, 2/255.0)),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 14),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.white),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 12)
    ])

    # Create the table for exits
    exit_table = Table(exit_data, colWidths='*')
    exit_table.setStyle(table_style)
    content.append(exit_table)

    # Totals for exits
    exits_total_usd = sum(row.montant for exit in exits_qs for row in RowExit.objects.filter(exit=exit, devise='USD'))
    exits_total_cdf = sum(row.montant for exit in exits_qs for row in RowExit.objects.filter(exit=exit, devise='CDF'))
    content.append(Spacer(1, 12))
    content.append(Paragraph(f'<strong>Total USD:</strong> {exits_total_usd} USD', style_heading))
    content.append(Paragraph(f'<strong>Total CDF:</strong> {exits_total_cdf} CDF', style_heading))
    content.append(Spacer(1, 12))
    content.append(Paragraph('Sorties', style_title_2))
    # Prepare data for entries table
    entry_data = [['Type', 'Montant USD', 'Montant CDF']]
    for entry in entries_qs:
        rows = RowEntry.objects.filter(entry=entry)
        for row in rows:
            entry_data.append([row.type[:20], str(row.montant) if row.devise == 'USD' else '', str(row.montant) if row.devise == 'CDF' else ''])

    # Create the table for entries
    entry_table = Table(entry_data, colWidths='*')
    entry_table.setStyle(table_style)
    content.append(entry_table)

    # Totals for entries
    entries_total_usd = sum(row.montant for entry in entries_qs for row in RowEntry.objects.filter(entry=entry, devise='USD'))
    entries_total_cdf = sum(row.montant for entry in entries_qs for row in RowEntry.objects.filter(entry=entry, devise='CDF'))
    content.append(Spacer(1, 12))
    content.append(Paragraph(f'<strong>Total USD:</strong> {entries_total_usd} USD', style_heading))
    content.append(Paragraph(f'<strong>Total CDF:</strong> {entries_total_cdf} CDF', style_heading))

    content.append(Spacer(1, 12))
    content.append(Paragraph('<para align=center>Que Dieu vous bénisse !</para>', style_normal))

    content.append(Spacer(1, 10))

    # Signatures
    signatures = [
        ['Emetteur/Département', '', 'Finances', '', 'Pasteur en charge des finances'],
        ['', '', '', '', ''],
        ['', '', '', '', '']
    ]
    
    signature_table = Table(signatures, colWidths=[150, 30, 150, 30, 200])
    signature_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 18)
    ]))
    content.append(signature_table)
    
    doc.build(content)

    pdf_content = buffer.getvalue()
    buffer.close()

    response = HttpResponse(pdf_content, content_type='application/pdf')
    response['Content-Disposition'] = f'inline; filename="monthly_report_{month.strftime("%Y_%m")}.pdf"'
    return response