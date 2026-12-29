import csv, json, os
from django.conf import settings
from django.contrib.auth import login,views as auth
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.shortcuts import render,redirect
from django.urls import path,include

@login_required
def dashboard(request):
    d=json.loads((settings.BASE_DIR/"forecast.json").read_text())
    with (settings.BASE_DIR.parent/"price_data.csv").open(newline="",encoding="utf-8") as source:
        history=[{"date":row["date"][:7],"price":float(row["avg_monthly_price"])}
                 for row in csv.DictReader(source)]
    d["history"]=history
    actual_by_date={row["date"]:row for row in history}
    forecast_by_date={row["date"]:row for row in d["forecast"]}
    available_dates=sorted(set(actual_by_date)|set(forecast_by_date))
    selected=request.GET.get("month")
    if selected not in available_dates:
        selected=available_dates[-1]
    if selected in forecast_by_date:
        row=forecast_by_date[selected]
        selected_row={"date":selected,"value":row["forecast"],"low":row["low"],"high":row["high"],
                      "range":row["high"]-row["low"],"is_forecast":True}
    else:
        row=actual_by_date[selected]
        selected_row={"date":selected,"value":row["price"],"is_forecast":False}
    return render(request,"dashboard.html",{"d":d,"selected":selected,"selected_row":selected_row,
                                           "date_min":available_dates[0],"date_max":available_dates[-1]})

def signup(request):
    form=UserCreationForm(request.POST or None)
    if form.is_valid():
        login(request,form.save(),backend="django.contrib.auth.backends.ModelBackend"); return redirect("/")
    return render(request,"registration/form.html",{"form":form,"title":"Create account"})

urlpatterns=[path("",dashboard),path("accounts/signup/",signup),
 path("accounts/login/",auth.LoginView.as_view(template_name="registration/form.html",
      extra_context={"title":"Log in","google_configured":bool(os.getenv("GOOGLE_OAUTH_CLIENT_ID") and os.getenv("GOOGLE_OAUTH_CLIENT_SECRET"))}),name="login"),
 path("accounts/logout/",auth.LogoutView.as_view(),name="logout"),
 path("accounts/",include("allauth.urls"))]
