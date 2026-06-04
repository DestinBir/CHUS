from django.urls import path
from .views import all_entries, all_exits, one_entry, one_exit, validate_entry, validate_exit, delete_entry, delete_exit, create_entry, create_exit, reject_entry, reject_exit, all_pending_entry, all_pending_exits, generate_entry_pdf, generate_exit_pdf
from .views import daily_report, monthly_report, weekly_report, reports, annual_report, generate_annual_report_pdf, generate_monthly_report_pdf
urlpatterns = [
    path('all_entries/', all_entries, name='all_entries'),
    path('all_exits/', all_exits, name='all_exits'),
    path('all_pending_entry/', all_pending_entry, name='pending_entry'),
    path('all_pending_exit/', all_pending_exits, name='pending_exit'),
    path('one_entry/<int:id>/', one_entry, name='one_entry'),
    path('one_exit/<int:id>/', one_exit, name='one_exit'),
    path('validate_entry/<int:id>/', validate_entry, name='validate_entry'),
    path('validate_exit/<int:id>/', validate_exit, name='validate_exit'),
    path('reject_entry/<int:id>/', reject_entry, name='reject_entry'),
    path('reject_exit/<int:id>/', reject_exit, name='reject_exit'),
    path('delete_entry/<int:id>/', delete_entry, name='delete_entry'),
    path('delete_exit/<int:id>/', delete_exit, name='delete_exit'),
    path('create_entry/', create_entry, name='create_entry'),
    path('create_exit/', create_exit, name='create_exit'),
    path('generate_entry_pdf/<int:id>/', generate_entry_pdf, name='entry_pdf'),
    path('generate_exit_pdf/<int:id>/', generate_exit_pdf, name='exit_pdf'),
    path('daily/', daily_report, name='daily'),
    path('monthly/', monthly_report, name='monthly'),
    path('weekly/', weekly_report, name='weekly'),
    path('report/', reports, name='report'),
    path('generate_annual_report_pdf/', generate_annual_report_pdf, name='annual_pdf'),
    path('generate_monthly_report_pdf/', generate_monthly_report_pdf, name='monthly_pdf'),
    path('annual/', annual_report, name='annual'),
] 