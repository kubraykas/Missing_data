"""
Test veri setleri oluşturucu.
Her biri farklı bir eksiklik mekanizmasını (MCAR, MAR, MNAR) ve
farklı yöntem gruplarını test etmek için tasarlanmıştır.
"""
import numpy as np
import pandas as pd
from pathlib import Path

np.random.seed(42)
OUT = Path(__file__).parent

# ─────────────────────────────────────────────────────────────────────────────
# 1. TITANIC-STYLE  │  MCAR + MAR  │  Mixed types  │  n=891
#    Uygun yöntemler: Complete Case, Hot Deck, MICE, Regression Imputation
# ─────────────────────────────────────────────────────────────────────────────
def make_titanic_style(n=891):
    survived  = np.random.binomial(1, 0.38, n)
    pclass    = np.random.choice([1, 2, 3], n, p=[0.24, 0.21, 0.55])
    sex       = np.random.choice(["male", "female"], n, p=[0.65, 0.35])
    age       = np.clip(np.random.normal(29.7, 14.5, n), 0.5, 80)
    sibsp     = np.random.choice(range(9), n, p=[0.682,0.230,0.040,0.020,0.010,0.008,0.004,0.003,0.003])
    parch     = np.random.choice(range(7), n, p=[0.760,0.130,0.080,0.014,0.010,0.004,0.002])
    fare      = np.where(pclass==1, np.random.exponential(60,n),
                np.where(pclass==2, np.random.exponential(20,n),
                                    np.random.exponential(10,n)))
    embarked  = np.random.choice(["S","C","Q"], n, p=[0.72,0.19,0.09])

    df = pd.DataFrame(dict(
        survived=survived, pclass=pclass, sex=sex,
        age=age, sibsp=sibsp, parch=parch,
        fare=fare, embarked=embarked
    ))

    # MCAR – Age %20
    df.loc[np.random.random(n) < 0.20, "age"] = np.nan
    # MAR – Fare eksik olma ihtimali 3. sınıf yolcularda daha yüksek
    mar_mask = (df["pclass"] == 3) & (np.random.random(n) < 0.10)
    df.loc[mar_mask, "fare"] = np.nan
    # MCAR – Embarked %1
    df.loc[np.random.random(n) < 0.01, "embarked"] = np.nan

    df.to_csv(OUT / "titanic_style.csv", index=False)
    print(f"[1] titanic_style.csv  → {df.shape}  eksik: {df.isnull().sum().sum()}")

# ─────────────────────────────────────────────────────────────────────────────
# 2. HEALTH SURVEY  │  MNAR  │  Survey / Socio-economic  │  n=500
#    Uygun yöntemler: Selection Model, Pattern Mixture, Bayesian MNAR,
#                     Sensitivity Analysis, IPW
# ─────────────────────────────────────────────────────────────────────────────
def make_health_survey(n=500):
    age        = np.clip(np.random.normal(45, 15, n), 18, 85).round(1)
    education  = np.random.choice(["primary","secondary","university","postgrad"], n,
                                   p=[0.15,0.40,0.35,0.10])
    income     = np.clip(np.random.lognormal(10.2, 0.6, n), 5000, 150000).round(0)
    bmi        = np.clip(np.random.normal(26.5, 5, n), 14, 50).round(1)
    bp_systolic= np.clip(np.random.normal(120, 18, n), 80, 200).round(0)
    smoker     = np.random.binomial(1, 0.22, n)
    health_score = np.clip(10 - 0.03*(bmi-22)**2 - 0.02*(bp_systolic-120) + np.random.normal(0,1,n), 0, 10).round(2)

    df = pd.DataFrame(dict(
        age=age, education=education, income=income,
        bmi=bmi, bp_systolic=bp_systolic, smoker=smoker, health_score=health_score
    ))

    # MNAR – Yüksek gelirli kişiler gelirini daha az raporluyor
    mnar_prob  = np.where(income > 80000, 0.45, np.where(income > 50000, 0.20, 0.05))
    df.loc[np.random.random(n) < mnar_prob, "income"] = np.nan
    # MAR – BMI eksikliği yaşlılarda daha fazla
    mar_mask   = (age > 65) & (np.random.random(n) < 0.25)
    df.loc[mar_mask, "bmi"] = np.nan
    # MCAR – health_score %8
    df.loc[np.random.random(n) < 0.08, "health_score"] = np.nan

    df.to_csv(OUT / "health_survey.csv", index=False)
    print(f"[2] health_survey.csv  → {df.shape}  eksik: {df.isnull().sum().sum()}")

# ─────────────────────────────────────────────────────────────────────────────
# 3. AIR QUALITY TIME SERIES  │  MCAR + Blok eksiklik  │  Saatlik  │  n=8760
#    Uygun yöntemler: Kalman Filter, Longitudinal Mixed Model,
#                     Time Series Imputation, EM Algorithm
# ─────────────────────────────────────────────────────────────────────────────
def make_air_quality_ts(n=8760):  # 1 yıl saatlik
    t      = np.arange(n)
    trend  = 0.003 * t
    season = 15 * np.sin(2 * np.pi * t / 8760)   # yıllık
    daily  = 8  * np.sin(2 * np.pi * t / 24)     # günlük
    pm25   = np.clip(35 + trend + season + daily + np.random.normal(0, 5, n), 1, 300).round(1)
    pm10   = pm25 * np.random.uniform(1.3, 2.0, n) + np.random.normal(0, 3, n)
    no2    = np.clip(28 + 0.4*pm25 + np.random.normal(0, 4, n), 0, 200).round(1)
    o3     = np.clip(50 - 0.3*no2 + daily*2 + np.random.normal(0, 6, n), 0, 200).round(1)
    temp   = np.clip(15 + 12*np.sin(2*np.pi*t/8760 - 1) + 5*np.sin(2*np.pi*t/24) + np.random.normal(0,2,n), -10, 45).round(1)
    humidity = np.clip(60 - 0.3*temp + np.random.normal(0,8,n), 10, 100).round(1)

    dates  = pd.date_range("2023-01-01", periods=n, freq="h")
    df     = pd.DataFrame(dict(datetime=dates, pm25=pm25, pm10=pm10.round(1),
                               no2=no2, o3=o3, temperature=temp, humidity=humidity))

    # MCAR – rastgele tek nokta eksiklik %5
    for col in ["pm25","no2","o3"]:
        df.loc[np.random.random(n) < 0.05, col] = np.nan

    # Blok eksiklik – sensör bakım dönemleri (3 ayrı blok, 12-48 saat)
    for _ in range(3):
        start = np.random.randint(0, n - 48)
        length = np.random.randint(12, 48)
        df.loc[start:start+length, "pm25"] = np.nan
        df.loc[start:start+length, "pm10"] = np.nan

    # Humidity MAR – aşırı sıcaklıkta eksik
    df.loc[(temp > 35) & (np.random.random(n) < 0.30), "humidity"] = np.nan

    df.to_csv(OUT / "air_quality_timeseries.csv", index=False)
    print(f"[3] air_quality_timeseries.csv → {df.shape}  eksik: {df.isnull().sum().sum()}")

# ─────────────────────────────────────────────────────────────────────────────
# 4. EMPLOYEE HR  │  MAR  │  Mixed categorical+numeric  │  n=1000
#    Uygun yöntemler: MICE, Mean Imputation, Regression, Hot Deck,
#                     General Location Model, Conditional Mean
# ─────────────────────────────────────────────────────────────────────────────
def make_employee_hr(n=1000):
    dept        = np.random.choice(["Engineering","Sales","HR","Finance","Operations"], n,
                                    p=[0.30,0.25,0.10,0.15,0.20])
    gender      = np.random.choice(["M","F","Other"], n, p=[0.53,0.45,0.02])
    age         = np.clip(np.random.normal(38, 10, n), 22, 65).round(0)
    tenure      = np.clip(np.random.exponential(5, n), 0, 30).round(1)
    salary      = np.where(dept=="Engineering", np.random.normal(85000,15000,n),
                  np.where(dept=="Finance",     np.random.normal(75000,12000,n),
                  np.where(dept=="Sales",       np.random.normal(60000,18000,n),
                  np.where(dept=="HR",          np.random.normal(55000,10000,n),
                                                np.random.normal(65000,12000,n)))))
    salary      = np.clip(salary, 25000, 200000).round(0)
    performance = np.clip(np.random.normal(3.2, 0.8, n), 1, 5).round(2)
    satisfaction= np.clip(np.random.normal(3.5, 1.0, n), 1, 5).round(2)
    training_hrs= np.clip(np.random.poisson(20, n), 0, 80)

    df = pd.DataFrame(dict(
        department=dept, gender=gender, age=age, tenure=tenure,
        salary=salary, performance=performance,
        satisfaction=satisfaction, training_hours=training_hrs
    ))

    # MAR – Maaş eksikliği kıdemli çalışanlarda daha az (şeffaflık)
    mar_prob = np.where(tenure > 10, 0.05, 0.15)
    df.loc[np.random.random(n) < mar_prob, "salary"] = np.nan
    # MAR – Satisfaksiyon eksikliği düşük performanslı çalışanlarda daha fazla
    mar_prob2 = np.where(performance < 2.5, 0.35, 0.05)
    df.loc[np.random.random(n) < mar_prob2, "satisfaction"] = np.nan
    # MCAR – training_hours %10
    df.loc[np.random.random(n) < 0.10, "training_hours"] = np.nan

    df.to_csv(OUT / "employee_hr.csv", index=False)
    print(f"[4] employee_hr.csv    → {df.shape}  eksik: {df.isnull().sum().sum()}")

# ─────────────────────────────────────────────────────────────────────────────
# 5. CLINICAL TRIAL  │  MNAR (dropout)  │  Longitudinal  │  n=300 × 6 visit
#    Uygun yöntemler: Shared Parameter Model, Pattern Mixture,
#                     Longitudinal Mixed Model, Multiple Imputation (monotone)
# ─────────────────────────────────────────────────────────────────────────────
def make_clinical_trial(n_patients=300, n_visits=6):
    records = []
    for pid in range(n_patients):
        treatment = np.random.choice(["placebo","low_dose","high_dose"], p=[0.33,0.34,0.33])
        baseline  = np.random.normal(55, 12)   # başlangıç semptom skoru (yüksek = kötü)
        dropped   = False
        for visit in range(1, n_visits+1):
            if dropped:
                records.append(dict(patient_id=pid, visit=visit,
                                    treatment=treatment, baseline=round(baseline,1),
                                    symptom_score=np.nan, side_effect=np.nan,
                                    bp=np.nan, dropout=1))
                continue
            effect    = {"placebo": 0, "low_dose": -8, "high_dose": -18}[treatment]
            score     = baseline + effect * (visit/n_visits) + np.random.normal(0, 5)
            score     = max(0, round(score, 1))
            side_eff  = round(np.random.uniform(0, 3) + (0.5 if treatment=="high_dose" else 0), 1)
            bp        = round(np.random.normal(125, 15), 1)

            # MNAR dropout – kötü gidişat veya yan etki yüksekse daha fazla terk
            dropout_p = 0.02 + 0.03 * max(0, score - 50) / 50 + 0.05 * max(0, side_eff - 2)
            if np.random.random() < dropout_p:
                dropped = True
            records.append(dict(patient_id=pid, visit=visit,
                                 treatment=treatment, baseline=round(baseline,1),
                                 symptom_score=score if not dropped else np.nan,
                                 side_effect=side_eff if not dropped else np.nan,
                                 bp=bp if not dropped else np.nan,
                                 dropout=int(dropped)))

    df = pd.DataFrame(records)
    df.to_csv(OUT / "clinical_trial_longitudinal.csv", index=False)
    print(f"[5] clinical_trial_longitudinal.csv → {df.shape}  eksik: {df.isnull().sum().sum()}")

# ─────────────────────────────────────────────────────────────────────────────
# 6. STUDENT PERFORMANCE  │  MCAR + MAR  │  Education  │  n=600
#    Uygun yöntemler: Mean Imputation, Regression, MICE, Bayesian,
#                     Conditional Mean, Available Case
# ─────────────────────────────────────────────────────────────────────────────
def make_student_performance(n=600):
    school_type  = np.random.choice(["public","private"], n, p=[0.65,0.35])
    gender       = np.random.choice(["M","F"], n)
    parent_edu   = np.random.choice(["none","high_school","bachelor","master"], n,
                                     p=[0.10,0.45,0.35,0.10])
    study_hours  = np.clip(np.random.normal(5, 2.5, n), 0, 15).round(1)
    absences     = np.clip(np.random.poisson(6, n), 0, 40)
    math_score   = np.clip(
        50 + 3*study_hours - 0.5*absences
        + np.where(parent_edu=="master",10,np.where(parent_edu=="bachelor",5,0))
        + np.where(school_type=="private",5,0)
        + np.random.normal(0, 10, n), 0, 100).round(1)
    reading_score= np.clip(math_score * 0.85 + np.random.normal(5,8,n), 0, 100).round(1)
    writing_score= np.clip(math_score * 0.80 + np.random.normal(3,9,n), 0, 100).round(1)
    final_grade  = np.clip((math_score + reading_score + writing_score)/3, 0, 100).round(1)

    df = pd.DataFrame(dict(
        school_type=school_type, gender=gender, parent_education=parent_edu,
        study_hours=study_hours, absences=absences,
        math_score=math_score, reading_score=reading_score,
        writing_score=writing_score, final_grade=final_grade
    ))

    # MCAR – study_hours %15
    df.loc[np.random.random(n) < 0.15, "study_hours"] = np.nan
    # MAR – Düşük notlu öğrencilerin math_score eksik olma ihtimali yüksek (utanç)
    mar_p = np.where(final_grade < 50, 0.25, 0.05)
    df.loc[np.random.random(n) < mar_p, "math_score"] = np.nan
    # MCAR – absences %8
    df.loc[np.random.random(n) < 0.08, "absences"] = np.nan

    df.to_csv(OUT / "student_performance.csv", index=False)
    print(f"[6] student_performance.csv → {df.shape}  eksik: {df.isnull().sum().sum()}")

# ─────────────────────────────────────────────────────────────────────────────
# 7. E-COMMERCE SALES  │  MAR + MCAR  │  Retail  │  n=2000
#    Uygun yöntemler: Hot Deck, Regression, MICE, Mean Imputation,
#                     Bootstrap SE, Available Case
# ─────────────────────────────────────────────────────────────────────────────
def make_ecommerce(n=2000):
    category    = np.random.choice(["Electronics","Clothing","Home","Sports","Books"], n,
                                    p=[0.25,0.30,0.20,0.15,0.10])
    price       = np.where(category=="Electronics", np.random.lognormal(5.5, 0.7, n),
                  np.where(category=="Clothing",    np.random.lognormal(3.8, 0.5, n),
                  np.where(category=="Home",        np.random.lognormal(4.2, 0.6, n),
                  np.where(category=="Sports",      np.random.lognormal(4.0, 0.5, n),
                                                    np.random.lognormal(3.0, 0.4, n)))))
    price       = price.round(2)
    quantity    = np.clip(np.random.poisson(2, n), 1, 20)
    rating      = np.clip(np.random.normal(4.0, 0.8, n), 1, 5).round(1)
    review_count= np.clip(np.random.exponential(50, n), 0, 2000).round(0)
    discount    = np.clip(np.random.beta(2, 8, n) * 0.5, 0, 0.5).round(2)
    delivery_days=np.clip(np.random.poisson(4, n), 1, 30)
    revenue     = (price * quantity * (1 - discount)).round(2)

    df = pd.DataFrame(dict(
        category=category, price=price, quantity=quantity, rating=rating,
        review_count=review_count, discount=discount,
        delivery_days=delivery_days, revenue=revenue
    ))

    # MAR – Düşük fiyatlı ürünlerde rating eksik olma ihtimali yüksek
    mar_p = np.where(price < 20, 0.20, 0.05)
    df.loc[np.random.random(n) < mar_p, "rating"] = np.nan
    # MCAR – review_count %12
    df.loc[np.random.random(n) < 0.12, "review_count"] = np.nan
    # MAR – discount bilgisi yüksek satışlı ürünlerde daha az eksik
    mar_p2 = np.where(revenue > 500, 0.03, 0.15)
    df.loc[np.random.random(n) < mar_p2, "discount"] = np.nan

    df.to_csv(OUT / "ecommerce_sales.csv", index=False)
    print(f"[7] ecommerce_sales.csv → {df.shape}  eksik: {df.isnull().sum().sum()}")

# ─────────────────────────────────────────────────────────────────────────────
# 8. ENVIRONMENTAL MONITORING  │  Çok değişkenli MCAR/MAR  │  n=1500
#    Uygun yöntemler: EM Algorithm, MVN Imputation, Multiple Imputation,
#                     FIML, ECM/ECME, Sweep Operator
# ─────────────────────────────────────────────────────────────────────────────
def make_environmental(n=1500):
    # Kovaryans yapısı ile çok değişkenli normal
    means  = [22, 65, 1013, 5.5, 15, 8.2, 6.5]
    cov    = np.array([
        [25,  -20,  -5,   2,  10,  -3,  -2],
        [-20,  200,  10, -15, -30,   8,   5],
        [-5,   10,   50, -3,  -8,   2,   1],
        [2,   -15,  -3,   4,   5,  -2,  -1],
        [10,  -30,  -8,   5,  30,  -5,  -3],
        [-3,    8,   2,  -2,  -5,   4,   1],
        [-2,    5,   1,  -1,  -3,   1,   3],
    ])
    cov = np.dot(cov.T, cov) / 100  # positive definite yap
    data = np.random.multivariate_normal(means, cov, n)
    df = pd.DataFrame(data, columns=["temperature","humidity","pressure",
                                      "wind_speed","solar_rad","soil_moisture","rainfall"])
    df = df.round(2)
    df["temperature"] = df["temperature"].clip(-10, 50)
    df["humidity"]    = df["humidity"].clip(10, 100)
    df["pressure"]    = df["pressure"].clip(950, 1080)
    df["wind_speed"]  = df["wind_speed"].abs().clip(0, 30)
    df["solar_rad"]   = df["solar_rad"].abs().clip(0, 35)
    df["soil_moisture"]= df["soil_moisture"].clip(0, 15)
    df["rainfall"]    = df["rainfall"].abs().clip(0, 15)

    # Çoklu MCAR – her değişken %10-18 arası
    for col, rate in zip(df.columns, [0.12, 0.15, 0.10, 0.18, 0.14, 0.12, 0.16]):
        df.loc[np.random.random(n) < rate, col] = np.nan

    df.to_csv(OUT / "environmental_monitoring.csv", index=False)
    print(f"[8] environmental_monitoring.csv → {df.shape}  eksik: {df.isnull().sum().sum()}")


if __name__ == "__main__":
    print("=" * 60)
    print("Test veri setleri oluşturuluyor...")
    print("=" * 60)
    make_titanic_style()
    make_health_survey()
    make_air_quality_ts()
    make_employee_hr()
    make_clinical_trial()
    make_student_performance()
    make_ecommerce()
    make_environmental()
    print("=" * 60)
    print("Tümü oluşturuldu → missing_data_dashboard/data/")
    print("=" * 60)
