"""
Method descriptions and metadata for all 49 missing data analysis methods.
"""

# ─────────────────────────────────────────────────────────────────────────────
# Matematiksel detaylar: her yöntem için genişletilebilir açıklama
# Markdown formatında yazılmıştır; frontend KaTeX ile render eder.
# ─────────────────────────────────────────────────────────────────────────────
MATH_DETAILS = {
    "01": """**Temel Mantık:** Gözlem $i$'nin eksiklik göstergesi $R_i = 1$ ise tam vaka, $R_i = 0$ ise eksik vakadır.

**Analiz edilen alt küme:**
$$\\mathcal{S}_{CC} = \\{i : R_{ij} = 1 \\text{ tüm } j \\text{ için}\\}$$

**MCAR koşulu altında yansızsızlık:**
$$E[\\hat{\\theta}_{CC}] = \\theta \\quad \\Leftrightarrow \\quad P(R=1 \\mid Y_{obs}, Y_{mis}) = P(R=1)$$

**Etkin örneklem büyüklüğü:** Eğer $p$ sütunun her biri $\\pi$ oranında MCAR eksikse:
$$n_{eff} = n \\cdot (1-\\pi)^p$$

**Uygulama:** `df.dropna()`""",

    "02": """**Pairwise deletion — Her hesaplama kendi örneklemini kullanır.**

**Korelasyon matrisi elemanı:**
$$r_{jk} = \\frac{\\sum_{i \\in \\mathcal{S}_{jk}}(y_{ij}-\\bar{y}_j)(y_{ik}-\\bar{y}_k)}{\\sqrt{\\sum_{i \\in \\mathcal{S}_{jk}}(y_{ij}-\\bar{y}_j)^2 \\cdot \\sum_{i \\in \\mathcal{S}_{jk}}(y_{ik}-\\bar{y}_k)^2}}$$

burada $\\mathcal{S}_{jk} = \\{i : R_{ij}=1 \\text{ ve } R_{ik}=1\\}$.

**Risk:** Farklı çiftler farklı $n_{jk}$ kullandığından matris pozitif yarı-tanımlı olmayabilir:
$$\\exists \\mathbf{a} : \\mathbf{a}^T \\hat{\\Sigma}_{PW} \\mathbf{a} < 0$$""",

    "03": """**Ortalama atama:** Eksik $y_{ij}$ değeri sütun ortalamasıyla doldurulur.

$$\\hat{y}_{ij} = \\bar{y}_j = \\frac{1}{n_j^{obs}}\\sum_{i: R_{ij}=1} y_{ij}$$

**Varyans deflasyonu:** Gerçek varyans $\\sigma^2$, atamadan sonra:
$$\\hat{\\sigma}^2_{after} = \\frac{n^{obs}}{n} \\hat{\\sigma}^2_{obs} < \\sigma^2$$

**Korelasyon bozulması:** İki sütun $j, k$ arasındaki korelasyon $\\rho_{jk}$ atamadan sonra:
$$\\hat{\\rho}_{jk}^{after} = \\hat{\\rho}_{jk}^{obs} \\cdot \\sqrt{\\frac{n_j^{obs}}{n} \\cdot \\frac{n_k^{obs}}{n}}$$

Eksiklik arttıkça korelasyon **sıfıra çekilir** (attenuation bias).""",

    "04": """**Kategorik değişken $Z$'ye göre gruplandırılmış atama:**

$$\\hat{y}_{ij} = \\bar{y}_{j|Z=z_i} = \\frac{1}{|\\mathcal{G}_{z_i}^{obs}|} \\sum_{k \\in \\mathcal{G}_{z_i}^{obs}} y_{kj}$$

**MAR koşulu:** $P(R_j=0 \\mid Y_j, \\mathbf{Z}) = P(R_j=0 \\mid \\mathbf{Z})$

**Grup ortalama tahmincisinin yanlılığı (MCAR altında):**
$$\\text{Bias}(\\hat{\\mu}_j) = 0, \\quad \\text{Var}(\\hat{\\mu}_j) = \\frac{\\sigma^2_j}{n_j^{obs}}$$

Grup içi varyans hâlâ küçülür; gruplararası farklar korunur.""",

    "05": """**KNN Hot Deck — En yakın donörden atama:**

**Uzaklık ölçütü (Mahalanobis):**
$$d(i,k) = \\sqrt{(\\mathbf{x}_i - \\mathbf{x}_k)^T \\hat{\\Sigma}^{-1}_{obs}(\\mathbf{x}_i - \\mathbf{x}_k)}$$

**Atama:**
$$\\hat{y}_{ij} = y_{dj}, \\quad d = \\arg\\min_{k: R_{kj}=1} d(i,k)$$

**Gerçek gözlem kullanımı:** Ortalama atamanın aksine dağılım şekli korunur:
$$F_{\\hat{Y}_j}(t) \\approx F_{Y_j^{obs}}(t)$$

$K > 1$ komşu için rastsal seçim varyansı artırır ama dağılımı iyileştirir.""",

    "06": """**Regresyon atama — tahmin edilen değer kullanılır:**

Gözlemlenen sütunlar $\\mathbf{x}_i$, eksik sütun $y_j$:
$$\\hat{y}_{ij} = \\hat{\\beta}_0 + \\hat{\\boldsymbol{\\beta}}^T \\mathbf{x}_i$$

**OLS tahmini** (tam vakalar üzerinde):
$$\\hat{\\boldsymbol{\\beta}} = (\\mathbf{X}_{obs}^T\\mathbf{X}_{obs})^{-1}\\mathbf{X}_{obs}^T\\mathbf{y}_{obs}$$

**Varyans deflasyonu:** Tahmin değerlerinin varyansı gerçek varyansın altında:
$$\\text{Var}(\\hat{Y}_j) = \\rho^2 \\sigma_j^2 < \\sigma_j^2$$

burada $\\rho^2 = R^2$ regresyonun açıklama gücüdür.""",

    "07": """**Stokastik regresyon — artık gürültü eklenir:**

$$\\hat{y}_{ij} = \\hat{\\beta}_0 + \\hat{\\boldsymbol{\\beta}}^T \\mathbf{x}_i + \\epsilon_i, \\quad \\epsilon_i \\sim N(0, \\hat{\\sigma}_\\epsilon^2)$$

**Artık varyansın tahmini:**
$$\\hat{\\sigma}_\\epsilon^2 = \\frac{1}{n^{obs}-p-1}\\sum_{i \\in obs}(y_{ij} - \\hat{y}_{ij})^2$$

**Varyans korunumu:**
$$\\text{Var}(\\hat{Y}_j^{stoch}) = \\rho^2\\sigma_j^2 + \\hat{\\sigma}_\\epsilon^2 \\approx \\sigma_j^2$$

Tek atama olduğundan belirsizlik tam aktarılamaz; çoklu atama ile birleştirilmesi tavsiye edilir.""",

    "08": """**Rubin (1987) çoklu atama — üç aşama:**

**1. Atama:** $M$ tamamlanmış veri seti $\\mathbf{Y}^{(m)}, m=1,\\dots,M$

**2. Analiz:** Her veri setinde parametre tahmini:
$$\\hat{\\theta}^{(m)}, \\quad \\hat{U}^{(m)} = \\text{Var}(\\hat{\\theta}^{(m)})$$

**3. Rubin Kuralları ile birleştirme:**
$$\\bar{\\theta} = \\frac{1}{M}\\sum_{m=1}^M \\hat{\\theta}^{(m)}$$
$$T = \\underbrace{\\bar{U}}_{\\text{ortalama varyans}} + \\underbrace{\\left(1+\\frac{1}{M}\\right)B}_{\\text{eksiklik varyansı}}$$

burada $B = \\frac{1}{M-1}\\sum(\\hat{\\theta}^{(m)}-\\bar{\\theta})^2$ (between-imputation varyansı).

**Relative efficiency:** $RE = \\left(1 + \\frac{\\lambda}{M}\\right)^{-1}$ ($\\lambda$: eksiklik oranı)""",

    "09": """**EM Algoritması — MVN modeli için kapalı form:**

**E-adımı:** Eksik değerlerin koşullu beklentisi hesaplanır:
$$E[Y_{mis} \\mid Y_{obs}, \\hat{\\mu}^{(t)}, \\hat{\\Sigma}^{(t)}]$$

Bölünmüş MVN formülü ile ($Y = [Y_1^{obs}, Y_2^{mis}]$):
$$\\hat{\\mu}_{2|1} = \\hat{\\mu}_2 + \\hat{\\Sigma}_{21}\\hat{\\Sigma}_{11}^{-1}(Y_1 - \\hat{\\mu}_1)$$
$$\\hat{\\Sigma}_{2|1} = \\hat{\\Sigma}_{22} - \\hat{\\Sigma}_{21}\\hat{\\Sigma}_{11}^{-1}\\hat{\\Sigma}_{12}$$

**M-adımı:** Beklenen yeterli istatistiklerden parametreler güncellenir:
$$\\hat{\\mu}^{(t+1)} = \\frac{1}{n}\\sum_i E[Y_i \\mid Y_i^{obs}]$$
$$\\hat{\\Sigma}^{(t+1)} = \\frac{1}{n}\\sum_i E[Y_iY_i^T \\mid Y_i^{obs}] - \\hat{\\mu}^{(t+1)}\\hat{\\mu}^{(t+1)T}$$

**Yakınsama:** $\\ell(\\hat{\\theta}^{(t+1)}) \\geq \\ell(\\hat{\\theta}^{(t)})$ her iterasyonda garanti.""",

    "10": """**FIML — Tam Bilgi Maksimum Olabilirlik:**

Her gözlem $i$ için mevcut değişkenler $Y_i^{obs}$'in log-olabilirliği:
$$\\ell_i(\\mu, \\Sigma) = -\\frac{p_i}{2}\\ln(2\\pi) - \\frac{1}{2}\\ln|\\Sigma_i| - \\frac{1}{2}(Y_i^{obs}-\\mu_i)^T\\Sigma_i^{-1}(Y_i^{obs}-\\mu_i)$$

burada $\\Sigma_i$, $\\Sigma$'nın $obs_i$ satır/sütunlarına göre alt matrisidir.

**Toplam log-olabilirlik:**
$$\\ell(\\mu,\\Sigma) = \\sum_{i=1}^n \\ell_i(\\mu,\\Sigma)$$

**Avantaj:** Eksik veri için hiçbir ön atama yapılmaz; parametreler doğrudan maksimize edilir.

**SEM yazılımlarında** (lavaan, Mplus) standart MCAR/MAR yöntemidir.""",

    "11": """**Bayesian Model — Önsel + Olabilirlik = Ardıl:**

$$p(\\theta, Y_{mis} \\mid Y_{obs}) \\propto p(Y_{obs}, Y_{mis} \\mid \\theta) \\cdot p(\\theta)$$

**MVN için konjüge önsel:**
$$\\mu \\mid \\Sigma \\sim N(\\mu_0, \\Sigma/\\kappa_0), \\quad \\Sigma \\sim \\text{InvWishart}(\\Psi_0, \\nu_0)$$

**MCMC (PyMC) ile ardıl örnekleme:**
1. $\\Sigma^{(t)} \\mid \\mu^{(t-1)}, Y$ örnekle
2. $\\mu^{(t)} \\mid \\Sigma^{(t)}, Y$ örnekle
3. $Y_{mis}^{(t)} \\mid \\mu^{(t)}, \\Sigma^{(t)}, Y_{obs}$ örnekle

**Çoklu atama:** $M$ ardıl çekimden $M$ tamamlanmış veri seti oluşturulur.""",

    "12": """**Gibbs Örneklemesi — Tam Koşullu Dağılımlar:**

$p$ değişken için tam koşullu:
$$p(Y_{mis,j} \\mid Y_{mis,-j}, Y_{obs}, \\theta)$$

MVN için bu dağılım:
$$Y_{mis,j} \\mid \\text{rest} \\sim N\\left(\\mu_{j|rest}, \\sigma^2_{j|rest}\\right)$$

**Algoritma ($T$ iterasyon):**
$$Y_{mis,1}^{(t)} \\sim p(Y_{mis,1} \\mid Y_{mis,2}^{(t-1)},\\dots,Y_{mis,p}^{(t-1)}, Y_{obs}, \\theta)$$
$$\\vdots$$
$$Y_{mis,p}^{(t)} \\sim p(Y_{mis,p} \\mid Y_{mis,1}^{(t)},\\dots,Y_{mis,p-1}^{(t)}, Y_{obs}, \\theta)$$

Burn-in ($B$) iterasyondan sonra: $M$ çekim → $M$ tamamlanmış veri seti.""",

    "13": """**Tanner & Wong (1987) — I ve P adımları:**

**I-adımı (Imputation):** Mevcut $\\theta^{(t)}$ kullanarak:
$$Y_{mis}^{(t)} \\sim p(Y_{mis} \\mid Y_{obs}, \\theta^{(t)})$$

**P-adımı (Posterior):** Tamamlanan veriden parametreler örneklenir:
$$\\theta^{(t+1)} \\sim p(\\theta \\mid Y_{obs}, Y_{mis}^{(t)})$$

**Stasyoner dağılım:** $t \\to \\infty$ ile:
$$(Y_{mis}^{(t)}, \\theta^{(t)}) \\to p(Y_{mis}, \\theta \\mid Y_{obs})$$

Gibbs örneklemesinin öncülü; modern MCMC'nin temel yapı taşıdır.""",

    "14": """**Monoton Örüntü:** $Y_1, Y_2, \\dots, Y_p$ sütunlarında $R_{i,j}=0 \\Rightarrow R_{i,k}=0$ ($k > j$).

**Sıralı faktorizasyon (MAR altında):**
$$p(Y_1,\\dots,Y_p) = p(Y_1)\\cdot p(Y_2|Y_1)\\cdots p(Y_p|Y_1,\\dots,Y_{p-1})$$

**Her adımda regresyon:**
$$Y_j \\mid Y_1,\\dots,Y_{j-1} \\sim N(\\mathbf{X}_{j-1}\\beta_j, \\sigma_j^2)$$

Parametreler yalnızca $R_j=1$ olan gözlemlerden tahmin edilir; daha önce tamamlanan sütunlar bilinen kabul edilir.""",

    "15": """**MVN Model — koşullu dağılımdan atama:**

$\\mathbf{Y} \\sim N_p(\\boldsymbol{\\mu}, \\boldsymbol{\\Sigma})$ varsayımı altında bölünmüş form:

$$\\begin{pmatrix}Y_{obs}\\\\Y_{mis}\\end{pmatrix} \\sim N\\left(\\begin{pmatrix}\\mu_{obs}\\\\\\mu_{mis}\\end{pmatrix}, \\begin{pmatrix}\\Sigma_{oo} & \\Sigma_{om}\\\\ \\Sigma_{mo} & \\Sigma_{mm}\\end{pmatrix}\\right)$$

**Koşullu dağılım:**
$$Y_{mis} \\mid Y_{obs} \\sim N(\\mu_{mis|obs},\\ \\Sigma_{mis|obs})$$

$$\\mu_{mis|obs} = \\mu_{mis} + \\Sigma_{mo}\\Sigma_{oo}^{-1}(Y_{obs}-\\mu_{obs})$$
$$\\Sigma_{mis|obs} = \\Sigma_{mm} - \\Sigma_{mo}\\Sigma_{oo}^{-1}\\Sigma_{om}$$

Parametreler EM ile tahmin edilir, atama Gibbs örneklemesiyle yapılır.""",

    "16": """**Sweep Operatörü — Kovaryans matris işlemleri:**

$k$'inci pivot üzerine sweep:
$$SWP[k]\\mathbf{A} : \\begin{cases} a_{kk} \\to -1/a_{kk} \\\\ a_{ki} \\to a_{ki}/a_{kk} \\\\ a_{ij} \\to a_{ij} - a_{ik}a_{kj}/a_{kk} \\end{cases}$$

**Regresyon katsayıları:**
Genişletilmiş kovaryans matrisine art arda sweep uygulanarak:
$$\\hat{\\boldsymbol{\\beta}} = \\Sigma_{oo}^{-1}\\Sigma_{om}$$

**EM'de kullanım:** E-adımındaki koşullu beklentiler, sweep ile $O(p^2)$ işlemde hesaplanır (matris inversiyonunun $O(p^3)$'e göre avantajlı).""",

    "17": """**ECM — Koşullu M-adımları:**

Standart M-adımı yerine $S$ koşullu adım:
$$\\theta_s^{(t+1)} = \\arg\\max_{\\theta_s} Q(\\theta_s, \\theta_{-s}^{(t+1/\\cdot)} \\mid \\theta^{(t)})$$

**MVN örneği — iki CM adımı:**
1. $\\hat{\\mu}^{(t+1)} = \\bar{Y}_{imp}^{(t)}$ (ortalama güncelleme)
2. $\\hat{\\Sigma}^{(t+1)} = \\frac{1}{n}\\sum_i E[(Y_i-\\hat{\\mu}^{(t+1)})(Y_i-\\hat{\\mu}^{(t+1)})^T \\mid Y_i^{obs}]$

**Monoton yakınsama:** Her CM adımı $Q$'yu artırır veya sabit tutar:
$$Q(\\theta^{(t+1)}) \\geq Q(\\theta^{(t)})$$

t-dağılımlı modellerde serbestlik derecesi CM adımıyla ayrı optimize edilir.""",

    "18": """**ECME — Gözlemlenen Veri Olabilirliği ile CM Adımları:**

Bazı CM adımlarında $Q$ yerine gözlemlenen olabilirlik $\\ell_{obs}$ maksimize edilir:
$$\\theta_s^{(t+1)} = \\arg\\max_{\\theta_s} \\ell_{obs}(\\theta_s, \\theta_{-s}^{(t+1/\\cdot)})$$

**t-dağılımlı model için serbestlik derecesi $\\nu$:**
$$\\nu^{(t+1)} = \\arg\\max_{\\nu} \\ell_{obs}(\\hat{\\mu}^{(t+1)}, \\hat{\\Sigma}^{(t+1)}, \\nu)$$

Bu adım sayısal optimizasyon gerektirir (Newton-Raphson) ancak ECM'den **çok daha hızlı yakınsar** çünkü $\\nu$ için tam olabilirlik kullanılır.""",

    "19": """**PX-EM — Parametre Genişletme:**

Genişletilmiş parametre uzayı $\\theta_{ext} = (\\theta, \\alpha)$:
$$p(Y \\mid \\theta_{ext}) = p(Y \\mid \\theta) \\quad \\forall \\alpha$$

**PX-E adımı:** Genişletilmiş modelde beklenti hesaplanır.

**PX-M adımı:** Genişletilmiş parametreler maksimize, ardından $\\theta$'ya yansıtılır:
$$\\theta^{(t+1)} = r(\\arg\\max_{\\theta_{ext}} Q_{ext})$$

**t-dağılımlı MVN için:**
Ölçek matrisi $\\Sigma = \\alpha \\Sigma_0$ olarak genişletilir; $\\alpha$ analitik güncellenir.

**Avantaj:** EM'den tipik olarak 5-10× daha hızlı yakınsama, uygulama ek değişiklik gerektirmez.""",

    "20": """**Bootstrap Standart Hataları — Parametrik olmayan yeniden örnekleme:**

**Algoritma ($B$ bootstrap tekrarı):**
$$\\mathbf{Y}^{*(b)} \\sim \\text{Uniform}\\{\\mathbf{y}_1, \\dots, \\mathbf{y}_n\\} \\quad (\\text{yerine koyarak})$$
$$\\hat{\\theta}^{*(b)} = T(\\mathbf{Y}^{*(b)}) \\quad (\\text{imputation + analiz})$$

**Bootstrap SE ve CI:**
$$\\widehat{SE}_B = \\sqrt{\\frac{1}{B-1}\\sum_{b=1}^B (\\hat{\\theta}^{*(b)} - \\bar{\\theta}^*)^2}$$

**Çoklu Atama ile kombinasyon:**
$$T_{boot-MI} = \\bar{U} + \\left(1+\\frac{1}{M}\\right)B_{boot}$$

Her bootstrap örnekleminde ayrı MI yapılarak hem örnekleme hem eksiklik belirsizliği yakalanır.""",

    "21": """**Jackknife — Sistematik Bırak-Bir-Çıkar:**

**Delete-1 Jackknife:**
$$\\hat{\\theta}_{(-i)} = T(\\mathbf{Y}_{-i}), \\quad i=1,\\dots,n$$

**Pseudo-değerler:**
$$\\tilde{\\theta}_i = n\\hat{\\theta} - (n-1)\\hat{\\theta}_{(-i)}$$

**Jackknife SE:**
$$\\widehat{SE}_{JK} = \\sqrt{\\frac{n-1}{n}\\sum_{i=1}^n (\\hat{\\theta}_{(-i)} - \\bar{\\theta}_{(.)} )^2}$$

**Bias düzeltmesi:**
$$\\hat{\\theta}_{BC} = n\\hat{\\theta} - (n-1)\\bar{\\theta}_{(.)}$$

Düzgün (smooth) istatistikler için $O(n^{-1})$ bias'ı düzeltir; medyan gibi düzgün olmayan istatistiklerde güvenilmez.""",

    "22": """**MICE — Zincirlenmiş Denklemler / FCS:**

$p$ değişken için $t$ iterasyonunda döngü:
$$Y_j^{(t)} \\sim p(Y_j \\mid Y_{-j}^{(t)}, R_j=0; \\hat{\\phi}_j^{(t)}) \\quad j=1,\\dots,p$$

**Model tipleri:**
- Sayısal: Bayesian doğrusal regresyon (`norm`)
- İkili: Lojistik regresyon (`logreg`)
- Sıralı: Orantılı odds (`polr`)
- Random Forest: PMM veya doğrudan (`rf`)

**miceforest (Random Forest):**
$$\\hat{y}_{ij} = \\frac{1}{T}\\sum_{t=1}^T f_t^{(RF)}(\\mathbf{x}_{i,-j})$$

**FCS tutarsızlığı riski:** $p(Y_1,\\dots,Y_p)$ için kapalı form üretimi garanti edilmez ancak pratikte yakınsama gözlemlenir.""",

    "23": """**Eksik Kovaryatlı Doğrusal Regresyon — EM tabanlı:**

Hedef model: $Y = \\beta_0 + \\boldsymbol{\\beta}_X^T \\mathbf{X} + \\epsilon$, $\\mathbf{X}$ kısmen eksik.

**Ortak model (joint modeling):**
$$p(Y, \\mathbf{X}) = p(Y \\mid \\mathbf{X}, \\beta)\\cdot p(\\mathbf{X} \\mid \\gamma)$$

**EM E-adımı:**
$$Q(\\theta) = E_{\\mathbf{X}_{mis}}[\\ell(\\beta, \\gamma \\mid Y, \\mathbf{X}) \\mid Y, \\mathbf{X}_{obs}]$$

**Tahmin yanlılığı (kaba imputation ile):**
$$\\text{Bias}(\\hat{\\beta}_X) \\approx -\\beta_X \\cdot \\frac{\\sigma^2_{mis}}{\\sigma^2_{obs} + \\sigma^2_{mis}}$$

Doğru EM ile bu yanlılık ortadan kalkar.""",

    "24": """**Eksik Verili Lojistik Regresyon:**

$$P(Y=1 \\mid \\mathbf{X}) = \\frac{1}{1+e^{-(\\beta_0 + \\boldsymbol{\\beta}^T \\mathbf{X})}}$$

**EM ile tahmin ($\\mathbf{X}$ eksikken):**

E-adımı: $E[\\mathbf{X}_{mis} \\mid \\mathbf{X}_{obs}, Y, \\theta^{(t)}]$

M-adımı: Ağırlıklı lojistik regresyon ile $\\beta^{(t+1)}$ güncellenir.

**Küçük örneklem sorunu (separation):**
Tam ayrışma durumunda $\\hat{\\beta} \\to \\infty$; Firth yöntemi penalizasyon ekler:
$$\\ell^*(\\beta) = \\ell(\\beta) + \\frac{1}{2}\\ln|\\mathcal{I}(\\beta)|$$""",

    "25": """**Boylamsal Karma Model (LME):**

$$Y_{it} = \\mathbf{x}_{it}^T \\boldsymbol{\\beta} + b_i + \\epsilon_{it}$$
$$b_i \\sim N(0, \\sigma_b^2), \\quad \\epsilon_{it} \\sim N(0, \\sigma^2)$$

**LOCF (İleri Taşıma):**
$$\\hat{y}_{it} = y_{i,t_{last}} \\quad \\text{(son gözlemlenen değer)}$$

**BOCF (Başlangıca Taşıma):**
$$\\hat{y}_{it} = y_{i,0} \\quad \\text{(başlangıç değeri)}$$

**MAR altında doğru yöntem:** LME veya MI — LOCF/BOCF yalnızca MNAR senaryolarında biyomedikal standart olarak kabul görür ve genellikle konservatif tahminler üretir.""",

    "26": """**Zaman Serisi İnterpolasyon Yöntemleri:**

**Doğrusal İnterpolasyon:**
$$\\hat{y}_t = y_{t_1} + \\frac{t - t_1}{t_2 - t_1}(y_{t_2} - y_{t_1})$$

**Kübik Spline:** Piecewise $3.$ derece polinom, türev sürekliliği zorlanır.

**ARIMA tabanlı:** $ARIMA(p,d,q)$ modeliyle tahmin:
$$\\phi(B)(1-B)^d Y_t = \\theta(B)\\epsilon_t$$

Eksik değerler Kalman filtresi ile ara değer olarak doldurulur.

**Spektral:** Fourier dönüşümü eksik segmentin frekans bileşenlerinden yeniden yapılandırılmasına olanak tanır.""",

    "27": """**Kalman Filtresi — Durum-Uzay Modeli:**

**Model:**
$$\\mathbf{s}_t = \\mathbf{F}\\mathbf{s}_{t-1} + \\mathbf{v}_t, \\quad \\mathbf{v}_t \\sim N(0,\\mathbf{Q})$$
$$Y_t = \\mathbf{H}\\mathbf{s}_t + w_t, \\quad w_t \\sim N(0,R)$$

**Öngörü (predict):**
$$\\hat{\\mathbf{s}}_{t|t-1} = \\mathbf{F}\\hat{\\mathbf{s}}_{t-1|t-1}$$
$$\\mathbf{P}_{t|t-1} = \\mathbf{F}\\mathbf{P}_{t-1|t-1}\\mathbf{F}^T + \\mathbf{Q}$$

**Güncelleme (update) — $Y_t$ eksikse atla:**
$$\\mathbf{K}_t = \\mathbf{P}_{t|t-1}\\mathbf{H}^T(\\mathbf{H}\\mathbf{P}_{t|t-1}\\mathbf{H}^T + R)^{-1}$$
$$\\hat{\\mathbf{s}}_{t|t} = \\hat{\\mathbf{s}}_{t|t-1} + \\mathbf{K}_t(Y_t - \\mathbf{H}\\hat{\\mathbf{s}}_{t|t-1})$$

**Düzleyici (smoother):** Tüm veriyi kullanarak geçmiş tahminleri iyileştirir — eksik değerlerin en iyi tahmincisidir.""",

    "28": """**Ölçüm Hatası Modeli — SIMEX:**

Gözlemlenen: $W = X + U$, $U \\sim N(0, \\sigma_u^2)$

**Simülasyon adımı ($\\lambda = 0, 0.5, 1, 1.5, 2$):**
$$W_{b,\\lambda} = W + \\sqrt{\\lambda}\\cdot U_b^*, \\quad U_b^* \\sim N(0, \\hat{\\sigma}_u^2)$$

Her $\\lambda$ için parametre tahmini $\\hat{\\theta}(\\lambda)$ yapılır.

**Ekstrapolasyon adımı:** $\\lambda = -1$'e (hatasız durum) doğrusal/kuadratik ekstrapolasyon:
$$\\hat{\\theta}_{SIMEX} = \\hat{g}(-1)$$

Eksik veri ile kombinasyonda: önce imputation, sonra SIMEX uygulanır.""",

    "29": """**Çok Değişkenli t-Dağılımı:**

$$Y \\sim t_\\nu(\\boldsymbol{\\mu}, \\boldsymbol{\\Sigma}) \\equiv N(\\boldsymbol{\\mu}, \\boldsymbol{\\Sigma}/u), \\quad u \\sim \\Gamma(\\nu/2, \\nu/2)$$

**ECME E-adımı — ağırlık hesabı:**
$$E[u_i \\mid Y_i^{obs}] = \\frac{\\nu + p_i^{obs}}{\\nu + d_i}$$

burada $d_i = (Y_i^{obs}-\\mu_i^{obs})^T (\\Sigma_i^{obs})^{-1}(Y_i^{obs}-\\mu_i^{obs})$.

**M-adımı — ağırlıklı güncelleme:**
$$\\hat{\\boldsymbol{\\mu}} = \\frac{\\sum_i \\hat{u}_i Y_i^{obs,imp}}{\\sum_i \\hat{u}_i}$$

$\\nu \\to \\infty$: Normal modele yaklaşır; $\\nu = 1$: Cauchy (en sağlam).""",

    "30": """**Huber M-Tahmincisi — Sağlam Regresyon:**

Kayıp fonksiyonu:
$$\\rho_H(r) = \\begin{cases} r^2/2 & |r| \\leq k \\\\ k|r| - k^2/2 & |r| > k \\end{cases}$$

**Etki fonksiyonu:**
$$\\psi_H(r) = \\rho_H'(r) = \\begin{cases} r & |r| \\leq k \\\\ k \\cdot \\text{sign}(r) & |r| > k \\end{cases}$$

**IRLS (Ağırlıklı En Küçük Kareler):**
$$\\hat{\\beta}^{(t+1)} = (\\mathbf{X}^T\\mathbf{W}^{(t)}\\mathbf{X})^{-1}\\mathbf{X}^T\\mathbf{W}^{(t)}\\mathbf{y}$$

burada $w_i^{(t)} = \\psi_H(r_i^{(t)})/r_i^{(t)}$.

Eksik değerler bu sağlam tahminle doldurulur; aykırı değerlerin etkisi kırpılır.""",

    "31": """**Çapraz Tablo Eksik Değer Atama:**

$I \\times J$ tablo için gözlemlenen hücre sayıları $\\{n_{ij}\\}$.

**EM ile bağımsızlık modeli:**
$$E[n_{ij}] = n \\cdot \\hat{p}_{i+} \\cdot \\hat{p}_{+j}$$

**E-adımı:** Eksik kategori atamaları:
$$\\hat{n}_{ij}^{(t+1)} = n_{ij}^{obs} + n_{mis} \\cdot \\hat{p}_{ij}^{(t)}$$

**M-adımı:** Frekansları güncelle:
$$\\hat{p}_{ij}^{(t+1)} = \\hat{n}_{ij}^{(t+1)} / n$$

Doymuş model: Her hücre ayrı tahmin edilir; bağımsızlık varsayımı gevşetilir.""",

    "32": """**Log-Doğrusal Model:**

$\\ln(m_{ijk\\dots}) = \\lambda + \\lambda_A^i + \\lambda_B^j + \\lambda_{AB}^{ij} + \\cdots$

**IPF (Yinelemeli Oransal Uydurma) ile EM:**
Kenar toplamlarını koruyarak beklenen frekanslar güncellenir.

**Eksik değer ataması:**
$$P(Y_{cat} = k \\mid Y^{obs}) \\propto m_{k \\mid obs}^{(EM)}$$

**Örnekleme:** Her eksik gözlem için kategori olasılıkları hesaplanır, çoklu atama için $M$ kez örnekleme yapılır.

**Bağımlılık modeli:** Tüm etkileşim terimleri dahil edilirse doymuş model elde edilir ve hiçbir kısıt zorlanmaz.""",

    "33": """**Genel Konum Modeli (Little & Schluchter 1985):**

$\\mathbf{Y} = (\\mathbf{Y}_c, \\mathbf{Y}_d)$: sürekli + ayrık değişkenler.

**Ortak model:**
$$p(\\mathbf{Y}_c, \\mathbf{Y}_d) = p(\\mathbf{Y}_d) \\cdot p(\\mathbf{Y}_c \\mid \\mathbf{Y}_d)$$

- $p(\\mathbf{Y}_d)$: Log-doğrusal model
- $p(\\mathbf{Y}_c \\mid \\mathbf{Y}_d = d)$: $N_q(\\boldsymbol{\\mu}_d, \\boldsymbol{\\Sigma})$

**EM parametreleri:**
$$\\{\\lambda_d\\}_d \\cup \\{\\boldsymbol{\\mu}_d\\}_d \\cup \\boldsymbol{\\Sigma}$$

Ortak kovaryans matrisi $\\boldsymbol{\\Sigma}$ tüm gruplar için ortaktır (homojenlik varsayımı).""",

    "34": """**Örüntü Karışım Modeli (Pattern Mixture):**

$S_i$: gözlem $i$'nin eksiklik örüntüsü.

**Marjinal dağılım:**
$$p(Y) = \\sum_s p(Y \\mid S=s) \\cdot P(S=s)$$

**Her örüntü için model:**
$$Y \\mid S=s \\sim N(\\boldsymbol{\\mu}_s, \\boldsymbol{\\Sigma}_s)$$

**Delta parametresi (MNAR sapması):**
$$\\mu_{mis,s} = \\mu_{obs,s} + \\Delta_s$$

$\\Delta_s = 0$: MAR; $\\Delta_s \\neq 0$: MNAR.

**Tipping point analizi:** Sonucu değiştiren minimum $|\\Delta|$ değeri belirlenir → araştırmacı bu değerin biyolojik/pratik olarak makul olup olmadığını yorumlar.""",

    "35": """**Seçim Modeli (Heckman):**

**Veri modeli:**
$$Y_i = \\mathbf{x}_i^T \\boldsymbol{\\beta} + \\epsilon_i$$

**Seçim modeli:**
$$R_i^* = \\mathbf{z}_i^T \\boldsymbol{\\gamma} + u_i, \\quad R_i = \\mathbb{1}(R_i^* > 0)$$

**Hata korelasyonu:** $\\text{Corr}(\\epsilon_i, u_i) = \\rho$ (MNAR kaynağı).

**Ters Mills oranı:**
$$\\lambda_i = \\frac{\\phi(\\mathbf{z}_i^T \\hat{\\boldsymbol{\\gamma}})}{\\Phi(\\mathbf{z}_i^T \\hat{\\boldsymbol{\\gamma}})}$$

**2-aşamalı tahmin:**
1. Probit ile $\\hat{\\boldsymbol{\\gamma}}$ tahmin et
2. $\\hat{\\lambda}_i$ dahil ederek OLS ile $\\boldsymbol{\\beta}$ tahmin et

**Tanımlama:** Araç değişken ($\\mathbf{z}$) gerektirir ($\\mathbf{z} \\not\\subset \\mathbf{x}$).""",

    "36": """**Ortak Parametre Modeli:**

Gizli değişken $b_i$ hem veri hem eksiklik sürecini yönetir:

$$Y_{it} \\mid b_i \\sim p(Y_{it} \\mid b_i, \\boldsymbol{\\beta})$$
$$R_{it} \\mid b_i \\sim \\text{Bernoulli}(\\text{logit}^{-1}(\\alpha_0 + \\alpha_1 b_i))$$
$$b_i \\sim N(0, \\sigma_b^2)$$

**Ortak olabilirlik:**
$$L(\\boldsymbol{\\beta}, \\boldsymbol{\\alpha}, \\sigma_b^2) = \\prod_i \\int p(Y_i \\mid b_i)\\cdot p(R_i \\mid b_i)\\cdot p(b_i)\\, db_i$$

İntegral Gauss-Hermite kuadratür veya MCMC ile yaklaşık hesaplanır.

Bu model hem MAR hem MNAR'ı $\\alpha_1$'in değerine göre kapsar.""",

    "37": """**Duyarlılık Analizi — Tipping Point:**

**MAR tahmin:** $\\hat{\\theta}_{MAR}$ başlangıç noktası.

**MNAR sapması:** $\\Delta$ parametresi ile eksik değerler kaydırılır:
$$Y_{mis,i} \\leftarrow Y_{mis,i} + \\Delta$$

Her $\\Delta$ için analiz tekrarlanır ve $\\theta(\\Delta)$ eğrisi çizilir.

**Tipping point $\\Delta^*$:**
$$\\Delta^* = \\arg\\min_{\\Delta} |\\theta(\\Delta) - \\theta_{critical}|$$

**Sigma metodolojisi:** Sapma standart sapmalar cinsinden ifade edilir:
$$\\delta = \\Delta / \\sigma_Y$$

Sonucun $|\\delta| > 1$ için değişmesi durumunda bulgular sağlam kabul edilir.""",

    "38": """**Bayesian MNAR Model:**

$$p(\\theta, \\phi \\mid Y_{obs}, R) \\propto p(Y_{obs}, R \\mid \\theta, \\phi) \\cdot p(\\theta, \\phi)$$

**Pattern mixture çerçevesinde:**
$$p(Y_{mis} \\mid Y_{obs}, R, \\theta, \\phi) = p(Y_{mis} \\mid Y_{obs}, R=0, \\theta) \\cdot p(R=0 \\mid Y_{obs}, Y_{mis}, \\phi)$$

**Önsel dağılımlar (MNAR varsayımı altında):**
- $\\theta$: Veri modeli parametreleri için bilgi önsel
- $\\phi$: Eksiklik modeli için düzleştirici önsel

**MCMC algoritması:** No-U-Turn Sampler (NUTS) veya Metropolis-Hastings.

Tanımlama zayıf olduğundan önsel dağılım sonuçları doğrudan etkiler — **duyarlılık analizi zorunludur**.""",

    "39": """**IPW — Ters Olasılıkla Ağırlıklandırma:**

**Adım 1 — Eğilim skoru (propensity score):**
$$\\hat{e}_i = P(R_i = 1 \\mid \\mathbf{x}_i) = \\text{logit}^{-1}(\\hat{\\boldsymbol{\\gamma}}^T\\mathbf{x}_i)$$

**Adım 2 — IPW tahmincisi:**
$$\\hat{\\mu}_{IPW} = \\frac{1}{n}\\sum_{i: R_i=1} \\frac{Y_i}{\\hat{e}_i}$$

**Stabilize ağırlık:**
$$w_i^{stab} = \\frac{\\bar{e}}{\\hat{e}_i}, \\quad \\bar{e} = \\frac{1}{n}\\sum_i \\hat{e}_i$$

**Çift Sağlam (Doubly Robust) versiyon:**
$$\\hat{\\mu}_{DR} = \\hat{\\mu}_{IPW} + \\frac{1}{n}\\sum_i \\frac{R_i - \\hat{e}_i}{\\hat{e}_i}(Y_i - \\hat{m}_i)$$

$\\hat{e}_i$ veya $\\hat{m}_i$'den birinin doğru belirtilmesi yeterliyse tutarlı tahminci.""",

    "40": """**Sonradan Tabakalama (Poststratification):**

Nüfus sınıf boyutları $N_c$ biliniyorsa:

$$\\hat{\\mu}_{PS} = \\sum_{c=1}^C \\frac{N_c}{N} \\bar{y}_c$$

burada $\\bar{y}_c = \\frac{1}{n_c}\\sum_{i \\in c, R_i=1} y_i$.

**Ağırlık:**
$$w_i = \\frac{N_{c_i}/N}{n_{c_i}/n}$$

**MAR koşulu:** $P(R=1 \\mid Y) = P(R=1 \\mid c)$ — sınıf içinde MCAR.

**Varyans tahmininde dikkate alınan tasarım:**
$$\\widehat{\\text{Var}}(\\hat{\\mu}_{PS}) = \\sum_c \\left(\\frac{N_c}{N}\\right)^2 \\frac{s_c^2(1-f_c)}{n_c}$$""",

    "41": """**Raking / IPF — Yinelemeli Oransal Uydurma:**

Hedef: $r$ boyutlu kenar toplamları $\\{t_k\\}$ sağlanacak şekilde ağırlıklar $\\{w_i\\}$ ayarlanır.

**$k$'inci boyut için güncelleme:**
$$w_i^{(t+1)} = w_i^{(t)} \\cdot \\frac{t_k}{\\sum_{j \\in C_k} w_j^{(t)}}$$

**Yakınsama:** Her adım bir boyutun kenar toplamını sağlar; tüm boyutlar sırayla güncellenir.

**Yakınsama kriteri:**
$$\\max_k \\left|\\frac{\\sum_{i \\in C_k} w_i^{(t)} - t_k}{t_k}\\right| < \\varepsilon$$

IPF, minimum Kullback-Leibler uzaklığı olan $I(q \\| p)$'yi minimize eder.""",

    "42": """**ANCOVA — Başlangıç Değeri Kovaryatıyla Düzeltilmiş Analiz:**

$$Y_{post} = \\beta_0 + \\beta_1 Y_{base} + \\beta_2 T + \\epsilon$$

**Eksik $Y_{post}$ için MI:**
$$Y_{post,mis} \\sim p(Y_{post} \\mid Y_{base}, T, \\hat{\\beta}^{(m)})$$

**Rubin kurallarıyla birleştirilmiş tedavi etkisi:**
$$\\hat{\\beta}_2 = \\frac{1}{M}\\sum_{m=1}^M \\hat{\\beta}_2^{(m)}$$

**ICH E9(R1) — klinik deney standardı:**
Referans tabanlı MI (Jump-to-Reference, Copy-Reference) ile MNAR duyarlılık analizi yapılır.

$Y_{base}$ eksikse LOCF ile doldurulabilir; bu konservatif ama kabul görmüş bir yaklaşımdır.""",

    "43": """**Yates (1933) Faktöriyel Deneme:**

$I \\times J$ iki yönlü ANOVA'da bir gözlem $(i_0, j_0)$ eksikse tahmini değer:

$$\\hat{y}_{i_0 j_0} = \\frac{IR_i + JC_j - G}{(I-1)(J-1)}$$

burada:
- $I$: satır sayısı, $J$: sütun sayısı  
- $R_i$: $i_0$ satır toplamı, $C_j$: $j_0$ sütun toplamı, $G$: genel toplam

**Birden fazla eksik değer:** Yinelemeli uygulama gerekir — her eksik değer başlangıçta sıfır kabul edilir, diğerleri tahmin edilir, yakınsayana dek tekrarlanır.

**Serbestlik derecesi düzeltmesi:** Hata $df$ tahmin edilen her değer için 1 azaltılır.""",

    "44": """**Kaba Veri (Coarsened Data) Modeli:**

Gözlemlenen $A_i \\subseteq \\mathcal{Y}$: gerçek $Y_i$'nin içinde bulunduğu küme.

**CAR (Coarsening At Random) varsayımı:**
$$P(A_i \\mid Y_i) = P(A_i \\mid Y_i \\in A_i)$$

**Olabilirlik:**
$$L(\\theta) = \\prod_i \\int_{A_i} p(y \\mid \\theta)\\, dy$$

Eksik veri özel durum: $A_i = \\mathcal{Y}$ (tüm uzay).

**EM ile çözüm:**
E-adımı: $E[\\mathbb{1}(Y_i \\in A_i)] = P(A_i \\mid \\theta^{(t)})$  
M-adımı: Ağırlıklı ML.""",

    "45": """**Sansür Modeli — Tobit:**

$$Y_i^* = \\mathbf{x}_i^T \\boldsymbol{\\beta} + \\epsilon_i, \\quad \\epsilon_i \\sim N(0, \\sigma^2)$$

**Sağ sansür:** $Y_i = \\min(Y_i^*, c)$

**Tobit log-olabilirliği:**
$$\\ell(\\beta, \\sigma) = \\sum_{i: Y_i < c} \\ln\\phi\\left(\\frac{Y_i - \\mathbf{x}_i^T\\boldsymbol{\\beta}}{\\sigma}\\right) + \\sum_{i: Y_i = c} \\ln\\left[1 - \\Phi\\left(\\frac{c - \\mathbf{x}_i^T\\boldsymbol{\\beta}}{\\sigma}\\right)\\right]$$

**Koşullu beklenti:** $E[Y_i^* \\mid Y_i^* > c] = \\mathbf{x}_i^T\\boldsymbol{\\beta} + \\sigma \\cdot \\lambda\\left(\\frac{c - \\mathbf{x}_i^T\\boldsymbol{\\beta}}{\\sigma}\\right)$

burada $\\lambda(\\cdot)$ ters Mills oranıdır.""",

    "46": """**Little's MCAR Testi (1988):**

Her eksiklik örüntüsü $s$ için grup ortalamaları:
$$\\bar{\\mathbf{y}}_s = \\frac{1}{n_s}\\sum_{i \\in s} \\mathbf{y}_i^{obs_s}$$

**Test istatistiği:**
$$d^2 = \\sum_s n_s (\\bar{\\mathbf{y}}_s - \\hat{\\boldsymbol{\\mu}}_{obs_s})^T \\hat{\\boldsymbol{\\Sigma}}_{obs_s}^{-1}(\\bar{\\mathbf{y}}_s - \\hat{\\boldsymbol{\\mu}}_{obs_s})$$

**Null dağılımı (MCAR altında):**
$$d^2 \\xrightarrow{d} \\chi^2_{df}, \\quad df = \\sum_s p_s - q$$

burada $p_s$ her grupta gözlemlenen değişken sayısı, $q$ toplam parametre sayısıdır.

**Yorum:** $p \\geq 0.05$ → MCAR reddedilemiyor; $p < 0.05$ → sistematik eksiklik var (MAR/MNAR).""",

    "47": """**MAR Tanı Analizi:**

**Eksiklik göstergesi:** $M_j = \\mathbb{1}(R_j = 0)$

**Lojistik regresyon (her $j$ için):**
$$P(M_j = 1 \\mid \\mathbf{Y}_{obs}) = \\text{logit}^{-1}(\\alpha_0 + \\boldsymbol{\\alpha}^T \\mathbf{Y}_{obs})$$

$\\boldsymbol{\\alpha} \\neq 0$ → MAR; $\\boldsymbol{\\alpha} = 0$ → MCAR.

**Point-biserial korelasyon:**
$$r_{pb,jk} = \\text{Cor}(M_j, Y_k^{obs})$$

**Wald testi:** $H_0: \\boldsymbol{\\alpha} = 0$
$$W = \\hat{\\boldsymbol{\\alpha}}^T [\\widehat{\\text{Var}}(\\hat{\\boldsymbol{\\alpha}})]^{-1} \\hat{\\boldsymbol{\\alpha}} \\sim \\chi^2_q$$

**Sınır:** MAR ↔ MNAR ayrımı istatistiksel olarak mümkün değildir — $Y_{mis}$'e bağımlılık test edilemez.""",

    "48": """**MNAR Tanı Analizi:**

**Pattern mixture çerçevesinde test:**
Eksik örüntüler arasında parametre farkları:
$$H_0: \\boldsymbol{\\mu}_{Y|M=0} = \\boldsymbol{\\mu}_{Y|M=1}$$

**Seçim modeli kontrolü:**
$$\\rho = \\text{Cor}(\\epsilon_{outcome}, \\epsilon_{selection})$$

$\\rho \\neq 0$ → MNAR kanıtı.

**Olası MNAR belirleme (Wu & Carroll 1988):**
Boylamsal veride erken terk edenlerin terk ettikleri andaki değeri, kalanlara göre daha kötü ise MNAR varsayımı desteklenir.

**Not:** Bu analizler MNAR'ı **kanıtlayamaz** — sadece tutarsızlıkları ortaya çıkarır.""",

    "49": """**Gizli Değişken Modeli — Faktör Analizi Tabanlı:**

$$\\mathbf{Y}_i = \\boldsymbol{\\Lambda} \\mathbf{f}_i + \\boldsymbol{\\epsilon}_i$$

- $\\mathbf{f}_i \\sim N(0, \\mathbf{I}_k)$: $k$-boyutlu gizli faktörler
- $\\boldsymbol{\\Lambda}$: $p \\times k$ faktör yüklemeleri
- $\\boldsymbol{\\epsilon}_i \\sim N(0, \\boldsymbol{\\Psi})$: benzersiz hatalar

**Marjinal dağılım:**
$$\\mathbf{Y}_i \\sim N(0, \\boldsymbol{\\Lambda}\\boldsymbol{\\Lambda}^T + \\boldsymbol{\\Psi})$$

**EM ile tahmin (E-adımı):**
$$E[\\mathbf{f}_i \\mid \\mathbf{Y}_i^{obs}] = \\boldsymbol{\\Lambda}_{obs}^T (\\boldsymbol{\\Lambda}_{obs}\\boldsymbol{\\Lambda}_{obs}^T + \\boldsymbol{\\Psi}_{obs})^{-1} \\mathbf{Y}_i^{obs}$$

**Atama:**
$$\\hat{\\mathbf{Y}}_i^{mis} = \\boldsymbol{\\Lambda}_{mis} E[\\mathbf{f}_i \\mid \\mathbf{Y}_i^{obs}]$$

Yüksek korelasyonlu değişkenlerde faktör yapısı açık bilgi taşıdığı için atama kalitesi artar.""",
}

METHOD_DESCRIPTIONS = {
    "01": {
        "id": "01",
        "name": "Complete-Case Analysis",
        "name_tr": "Tam Vaka Analizi",
        "category": "Temel Yaklaşımlar",
        "assumption": "MCAR",
        "description": (
            "Yalnızca hiç eksik değer içermeyen gözlemler analitik işleme alınır. "
            "Eksik veri içeren tüm satırlar listwise silinir. MCAR varsayımı altında "
            "yansızsız tahminler üretir ancak istatistiksel güç kaybına yol açabilir."
        ),
        "pros": ["Hesaplama açısından basit", "MCAR altında yansızsız", "Uygulaması kolay"],
        "cons": ["MCAR varsayımı pratikte nadiren sağlanır", "Yüksek eksiklikte güç kaybı", "Örneklem boyutu küçülür"],
        "reference": "Little & Rubin (2020), Statistical Analysis with Missing Data, Wiley",
        "complexity": "Düşük",
        "mcar_ok": True, "mar_ok": False, "mnar_ok": False,
    },
    "02": {
        "id": "02",
        "name": "Available-Case Analysis",
        "name_tr": "Mevcut Vaka Analizi",
        "category": "Temel Yaklaşımlar",
        "assumption": "MCAR",
        "description": (
            "Her istatistiksel hesaplama için mevcut olan tüm gözlemler kullanılır. "
            "Farklı analizler farklı alt örneklemler üzerinde yapılabilir. "
            "Pairwise deletion olarak da bilinir."
        ),
        "pros": ["Complete-case'den daha fazla bilgi kullanır", "Esnektir"],
        "cons": ["Farklı analizlerde farklı örneklemler", "Tutarsız sonuçlar doğurabilir", "Matris pozitif-tanımlı olmayabilir"],
        "reference": "Little & Rubin (2020); Allison (2001), Missing Data, Sage",
        "complexity": "Düşük",
        "mcar_ok": True, "mar_ok": False, "mnar_ok": False,
    },
    "03": {
        "id": "03",
        "name": "Mean Imputation",
        "name_tr": "Ortalama Atama",
        "category": "Temel Yaklaşımlar",
        "assumption": "MCAR",
        "description": (
            "Eksik değerler, ilgili sütunun gözlemlenen ortalama (sayısal) veya mod (kategorik) "
            "değeriyle doldurulur. Hızlı ve basit bir yöntemdir ancak varyansı düşürür."
        ),
        "pros": ["Çok hızlı", "Uygulaması trivial", "Ortalama korunur"],
        "cons": ["Varyansı hafifletir", "Korelasyonları bozar", "Dağılım şeklini bozar"],
        "reference": "Donders et al. (2006), J Clin Epidemiol; Little & Rubin (2020)",
        "complexity": "Düşük",
        "mcar_ok": True, "mar_ok": False, "mnar_ok": False,
    },
    "04": {
        "id": "04",
        "name": "Conditional Mean Imputation",
        "name_tr": "Koşullu Ortalama Atama",
        "category": "Temel Yaklaşımlar",
        "assumption": "MAR",
        "description": (
            "Eksik değerler, gruplandırılmış alt örneklem ortalamalarıyla doldurulur. "
            "Kategorik bir değişkene göre gruplar oluşturulur ve her grup kendi ortalamasını kullanır."
        ),
        "pros": ["Basit ama daha bilgili", "Grup farklılıklarını korur"],
        "cons": ["Varyansı hâlâ düşürür", "Uygun gruplama değişkeni gerektirir"],
        "reference": "Little & Rubin (2020); Schafer & Graham (2002), Psychol Methods",
        "complexity": "Düşük",
        "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
    },
    "05": {
        "id": "05",
        "name": "Hot Deck Imputation",
        "name_tr": "Sıcak Deste Atama",
        "category": "Temel Yaklaşımlar",
        "assumption": "MAR",
        "description": (
            "Eksik değer içeren her gözlem için, gözlemlenen değişkenler açısından en benzer "
            "donör gözlem(ler) bulunur ve donörün değeri atanır. KNN tabanlı modern versiyonu kullanılır."
        ),
        "pros": ["Gerçek gözlenen değerleri kullanır", "Dağılım şeklini korur"],
        "cons": ["Büyük veri setlerinde yavaş", "Donör seçim yöntemi önemli"],
        "reference": "Andridge & Little (2010), Int Stat Rev; Ford (1983), J Am Stat Assoc",
        "complexity": "Orta",
        "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
    },
    "06": {
        "id": "06",
        "name": "Regression Imputation",
        "name_tr": "Regresyon Atama",
        "category": "Temel Yaklaşımlar",
        "assumption": "MAR",
        "description": (
            "Eksik değer içeren sütun bağımlı değişken, gözlemlenen diğer sütunlar bağımsız değişken "
            "olarak kullanılarak regresyon modeli kurulur. Tahmin edilen değerler eksik yerlere atanır."
        ),
        "pros": ["Kovaryat bilgisini kullanır", "MAR altında yansızsız"],
        "cons": ["Varyansı hafifletir", "Korelasyonları olduğundan fazla gösterir"],
        "reference": "Buck (1960), J R Stat Soc; Little & Rubin (2020)",
        "complexity": "Orta",
        "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
    },
    "07": {
        "id": "07",
        "name": "Stochastic Regression Imputation",
        "name_tr": "Stokastik Regresyon Atama",
        "category": "Temel Yaklaşımlar",
        "assumption": "MAR",
        "description": (
            "Regresyon atamasına, gerçek varyansı korumak için artık terimin tahminli standart hatasından "
            "örneklenen rastsal bir bileşen eklenir. Bu sayede varyans ve korelasyon yapısı daha iyi korunur."
        ),
        "pros": ["Varyansı daha iyi korur", "Regresyon atamasından üstün", "MAR altında yansızsız"],
        "cons": ["Tek imputation belirsizliği aktarmaz", "Artık dağılım normallik gerektirir"],
        "reference": "Heitjan & Little (1991), Stat Med; Little & Rubin (2020)",
        "complexity": "Orta",
        "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
    },
    "08": {
        "id": "08",
        "name": "Multiple Imputation (MI)",
        "name_tr": "Çoklu Atama",
        "category": "Çoklu Atama ve EM Ailesi",
        "assumption": "MAR",
        "description": (
            "M adet tamamlanmış veri seti oluşturulur, her biri ayrı analiz edilir ve Rubin kurallarıyla "
            "birleştirilir. Eksiklik belirsizliğini doğru şekilde yansıtır."
        ),
        "pros": ["Belirsizliği doğru aktarır", "MAR altında yansızsız", "Altın standart yöntem"],
        "cons": ["Hesaplama yoğun", "Birleştirme (pooling) karmaşıklığı", "M seçimi önemli"],
        "reference": "Rubin (1987), Multiple Imputation; Little & Rubin (2020)",
        "complexity": "Yüksek",
        "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
    },
    "09": {
        "id": "09",
        "name": "EM Algorithm",
        "name_tr": "EM Algoritması",
        "category": "Çoklu Atama ve EM Ailesi",
        "assumption": "MAR",
        "description": (
            "Beklenti-Maksimizasyon (EM) algoritması, E adımında eksik verilerin beklenen değerlerini "
            "hesaplar, M adımında ise model parametrelerini maksimize eder. MVN modeli için kapalı formlu çözüm mevcuttur."
        ),
        "pros": ["Log-likelihood'ı garanti artırır", "MAR altında tutarlı", "Parametrik"],
        "cons": ["Yerel optimuma takılabilir", "Yavaş yakınsama", "Standart hata hesabı ek adım gerektirir"],
        "reference": "Dempster, Laird & Rubin (1977), J R Stat Soc B; Little & Rubin (2020)",
        "complexity": "Yüksek",
        "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
    },
    "10": {
        "id": "10",
        "name": "FIML",
        "name_tr": "Tam Bilgi Maksimum Olabilirlik",
        "category": "Çoklu Atama ve EM Ailesi",
        "assumption": "MAR",
        "description": (
            "Tam Bilgi Maksimum Olabilirlik (FIML), her gözlem için mevcut değişkenlerin "
            "olabilirliğini maksimize eder; eksik değerleri açıkça doldurmak yerine parametreleri "
            "doğrudan tahmin eder."
        ),
        "pros": ["Tüm gözlemleri kullanır", "Yansızsız ve etkin (MAR)", "Veri silmez"],
        "cons": ["Normallik gerektirir", "Büyük modellerde yavaş", "Tek değişkenli için hazır paket az"],
        "reference": "Arbuckle (1996); Enders (2010), Applied Missing Data Analysis",
        "complexity": "Yüksek",
        "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
    },
    "11": {
        "id": "11",
        "name": "Bayesian Missing Data Model",
        "name_tr": "Bayesian Eksik Veri Modeli",
        "category": "Çoklu Atama ve EM Ailesi",
        "assumption": "MAR",
        "description": (
            "Eksik veriler gizli değişkenler olarak modellenir. Önsel dağılım atanır, "
            "ardıl dağılım MCMC ile örneklenir. PyMC ile tam Bayesian çıkarım yapılır."
        ),
        "pros": ["Tam belirsizlik ölçümü", "Önsel bilgi entegrasyonu", "Esnek model yapısı"],
        "cons": ["Çok yavaş (MCMC)", "Önsel seçim hassasiyeti", "Yakınsama kontrolü gerekir"],
        "reference": "Gelman et al. (2013), Bayesian Data Analysis; van Buuren (2018)",
        "complexity": "Çok Yüksek",
        "mcar_ok": True, "mar_ok": True, "mnar_ok": True,
    },
    "12": {
        "id": "12",
        "name": "Gibbs Sampling",
        "name_tr": "Gibbs Örneklemesi",
        "category": "Çoklu Atama ve EM Ailesi",
        "assumption": "MAR",
        "description": (
            "Gibbs örneklemesi, her değişken için tam koşullu dağılımdan sırayla örnekleme yaparak "
            "birleşik ardıl dağılıma yaklaşır. Çoklu atama için popüler MCMC yöntemidir."
        ),
        "pros": ["Tam ardıl dağılım", "Çok değişkenli yapıları doğru işler"],
        "cons": ["Yavaş yakınsama", "Zincir karıştırma kontrolü gerekir"],
        "reference": "Gelfand & Smith (1990), J Am Stat Assoc; Schafer (1997)",
        "complexity": "Çok Yüksek",
        "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
    },
    "13": {
        "id": "13",
        "name": "Data Augmentation",
        "name_tr": "Veri Büyütme",
        "category": "Çoklu Atama ve EM Ailesi",
        "assumption": "MAR",
        "description": (
            "Tanner ve Wong'un (1987) veri büyütme algoritması, I-adımı (imputation) ve "
            "P-adımı (posterior) arasında iteratif döngü kurar. Gibbs örneklemesinin öncülüdür."
        ),
        "pros": ["Bayesian çıkarım için güçlü", "MVN için tam çözüm"],
        "cons": ["Yavaş", "Parametre uzayı büyüdükçe zorlanır"],
        "reference": "Tanner & Wong (1987), J Am Stat Assoc",
        "complexity": "Çok Yüksek",
        "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
    },
    "14": {
        "id": "14",
        "name": "Monotone Missing Data Models",
        "name_tr": "Monoton Eksiklik Modelleri",
        "category": "Çoklu Atama ve EM Ailesi",
        "assumption": "MAR",
        "description": (
            "Monoton eksiklik örüntüsünde (sıralı değişkenlerde eksiklik), her adımda yalnızca "
            "bir değişken eklenerek ilerlemeli regresyon veya parametre genişletme uygulanır."
        ),
        "pros": ["Monoton örüntü için verimli", "Ardışık regresyonlarla uygulanabilir"],
        "cons": ["Sadece monoton örüntü için doğal", "Genel örüntüde zorlama gerekir"],
        "reference": "Little & Rubin (2020); Schafer (1997), Analysis of Incomplete Multivariate Data",
        "complexity": "Orta",
        "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
    },
    "15": {
        "id": "15",
        "name": "Multivariate Normal Model",
        "name_tr": "Çok Değişkenli Normal Model",
        "category": "Çoklu Atama ve EM Ailesi",
        "assumption": "MAR",
        "description": (
            "Veri çok değişkenli normal dağılım varsayımı altında modellenir. "
            "Eksik değerler, tam koşullu normal dağılımlardan örneklenerek doldurulur."
        ),
        "pros": ["Teorik olarak köklü", "EM ile etkin parametre tahmini"],
        "cons": ["Normallik varsayımı kısıtlayıcı", "Kategorik değişken desteği sınırlı"],
        "reference": "Schafer (1997); Little & Rubin (2020)",
        "complexity": "Yüksek",
        "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
    },
    "16": {
        "id": "16",
        "name": "Sweep Operator Methods",
        "name_tr": "Süpürme Operatörü Yöntemleri",
        "category": "Çoklu Atama ve EM Ailesi",
        "assumption": "MAR",
        "description": (
            "Sweep operatörü, kovaryans matrisini verimli şekilde işleyerek koşullu dağılımları "
            "ve regresyon katsayılarını hesaplar. EM algoritmasının MVN versiyonunun temelini oluşturur."
        ),
        "pros": ["Hesaplama açısından verimli", "Matris inversiyonunun alternatifi"],
        "cons": ["Sayısal kararsızlık riski", "Doğrusal modellere özgü"],
        "reference": "Beaton (1964); Dempster (1969); Little & Rubin (2020)",
        "complexity": "Yüksek",
        "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
    },
    "17": {
        "id": "17",
        "name": "ECM Algorithm",
        "name_tr": "ECM Algoritması",
        "category": "Çoklu Atama ve EM Ailesi",
        "assumption": "MAR",
        "description": (
            "Beklenti Koşullu Maksimizasyon (ECM) algoritması, M adımını sıralı koşullu "
            "maksimizasyon adımlarına böler. Tam EM'den daha basit ve her adımda olabilirliği artırır."
        ),
        "pros": ["M adımı daha basit", "Monoton yakınsama garantisi"],
        "cons": ["Standart EM'den daha yavaş", "Karmaşık modellerde uygulama zorluğu"],
        "reference": "Meng & Rubin (1993), Biometrika",
        "complexity": "Yüksek",
        "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
    },
    "18": {
        "id": "18",
        "name": "ECME Algorithm",
        "name_tr": "ECME Algoritması",
        "category": "Çoklu Atama ve EM Ailesi",
        "assumption": "MAR",
        "description": (
            "ECM'nin Genişletilmiş versiyonu (ECME), bazı CM adımlarında koşullu beklenti yerine "
            "gözlemlenen veri olabilirliğini maksimize eder. t-dağılımlı modellerde etkindir."
        ),
        "pros": ["ECM'den çok daha hızlı yakınsayabilir", "t-dağılımı için doğal"],
        "cons": ["ECM'den karmaşık", "Model özgü uygulama gerekir"],
        "reference": "Liu & Rubin (1994), Statistica Sinica",
        "complexity": "Yüksek",
        "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
    },
    "19": {
        "id": "19",
        "name": "PX-EM Algorithm",
        "name_tr": "PX-EM Algoritması",
        "category": "Çoklu Atama ve EM Ailesi",
        "assumption": "MAR",
        "description": (
            "Parametre Genişletme EM (PX-EM), genişletilmiş parametre uzayında EM uygular ve "
            "sonra orijinal parametrelere geri indirger. Standart EM'den genellikle daha hızlı yakınsar."
        ),
        "pros": ["EM'den hızlı yakınsama", "Kolay uygulanabilir"],
        "cons": ["Genişletme seçimi uzmanlık ister", "Sınırlı teorik rehberlik"],
        "reference": "Liu, Rubin & Wu (1998), Biometrika",
        "complexity": "Yüksek",
        "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
    },
    "20": {
        "id": "20",
        "name": "Bootstrap Standard Errors",
        "name_tr": "Bootstrap Standart Hataları",
        "category": "Çoklu Atama ve EM Ailesi",
        "assumption": "MCAR/MAR",
        "description": (
            "B bootstrap yeniden örneklemi oluşturulur; her örneklem için model parametreleri "
            "tahmin edilir; standart hatalar bootstrap dağılımından elde edilir. Çoklu atama ile birleştirilebilir."
        ),
        "pros": ["Model varsayımı gerekmez", "Küçük örneklemde güçlü"],
        "cons": ["Hesaplama yoğun", "Örneklem boyutu yeterli olmalı"],
        "reference": "Efron (1994), Ann Stat; Efron & Tibshirani (1993)",
        "complexity": "Yüksek",
        "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
    },
    "21": {
        "id": "21",
        "name": "Jackknife",
        "name_tr": "Bıçak Çakısı Yöntemi",
        "category": "Çoklu Atama ve EM Ailesi",
        "assumption": "MCAR/MAR",
        "description": (
            "Her seferinde bir gözlem çıkarılarak n model kurulur; standart hatalar bu n tahminin "
            "varyansından hesaplanır. Bootstrap'ın sistematik bir alternatifidir."
        ),
        "pros": ["Bootstrap'tan deterministik", "Bias düzeltmesi mümkün"],
        "cons": ["Yalnızca düzgün istatistiklerde geçerli", "n büyüdükçe yavaş"],
        "reference": "Quenouille (1949); Tukey (1958); Shao & Tu (1995)",
        "complexity": "Orta",
        "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
    },
    "22": {
        "id": "22",
        "name": "MICE (Chained Equations)",
        "name_tr": "Zincirlenmiş Denklemlerle Çoklu Atama",
        "category": "Çoklu Atama ve EM Ailesi",
        "assumption": "MAR",
        "description": (
            "Her değişken için ayrı bir imputation modeli kurulur ve döngüsel olarak "
            "birbirini besler. PMM, norm, logreg gibi alt yöntemlerle esnek bir çerçeve sunar. "
            "miceforest kütüphanesi Random Forest tabanlı MICE uygular."
        ),
        "pros": ["Esnek değişken türleri", "Uygulamada altın standart", "Varsayım esnekliği"],
        "cons": ["Koşullu tutarlılık garantisi yok", "Yavaş", "Konfigürasyon karmaşık"],
        "reference": "van Buuren & Groothuis-Oudshoorn (2011), J Stat Softw; van Buuren (2018)",
        "complexity": "Yüksek",
        "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
    },
    "23": {
        "id": "23",
        "name": "Linear Regression with Missing Covariates",
        "name_tr": "Eksik Kovaryatlı Doğrusal Regresyon",
        "category": "Regresyon Tabanlı Modeller",
        "assumption": "MAR",
        "description": (
            "Covariatlarda eksiklik varken doğrusal regresyon modeli kurulur. "
            "EM algoritması veya çoklu atama ile eksik kovaryatlar tahmin edilir ve "
            "regresyon katsayıları güncellenir."
        ),
        "pros": ["Regresyon çıktısını doğrudan ele alır", "MAR altında tutarlı"],
        "cons": ["Dağılım varsayımlarına bağlı", "Etkileşim terimlerinde zorlanır"],
        "reference": "Little (1992), J Am Stat Assoc; Scharfstein et al. (1999)",
        "complexity": "Orta",
        "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
    },
    "24": {
        "id": "24",
        "name": "Logistic Regression with Missing Data",
        "name_tr": "Eksik Verili Lojistik Regresyon",
        "category": "Regresyon Tabanlı Modeller",
        "assumption": "MAR",
        "description": (
            "İkili veya çok kategorili bir bağımlı değişken için lojistik regresyon modeli, "
            "eksik bağımsız değişkenlerle birlikte EM veya çoklu atama kullanılarak tahmin edilir."
        ),
        "pros": ["Kategorik sonuçlar için uygun", "Geniş uygulama alanı"],
        "cons": ["Küçük örneklemde ayrıştırma sorunu", "Yorumlama karmaşıklaşır"],
        "reference": "Ibrahim (1990), J Am Stat Assoc; Hosmer & Lemeshow (2000)",
        "complexity": "Orta",
        "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
    },
    "25": {
        "id": "25",
        "name": "Repeated Measures / Longitudinal",
        "name_tr": "Tekrarlı Ölçüm / Boylamsal Analiz",
        "category": "Zaman Serisi ve Uzamsal",
        "assumption": "MAR",
        "description": (
            "Boylamsal verideki eksiklik için karma model (LME) veya genelleştirilmiş tahmin "
            "denklemleri (GEE) kullanılır. LOCF veya lineer interpolasyon da sunulur."
        ),
        "pros": ["Tekrarlı ölçüm yapısını doğru modelar", "MAR altında geçerli"],
        "cons": ["Model yapısı karmaşık", "Yakınsama sorunları olabilir"],
        "reference": "Laird & Ware (1982), Biometrics; Fitzmaurice et al. (2011)",
        "complexity": "Yüksek",
        "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
    },
    "26": {
        "id": "26",
        "name": "Time Series Missing Data",
        "name_tr": "Zaman Serisi Eksik Veri",
        "category": "Zaman Serisi ve Uzamsal",
        "assumption": "MAR",
        "description": (
            "Zaman serisi verilerindeki eksiklik için ileri/geri taşıma (LOCF/BOCF), "
            "doğrusal/kübik interpolasyon veya ARIMA tabanlı tahmin kullanılır."
        ),
        "pros": ["Zamana bağlı yapıyı kullanır", "Birden fazla yöntem sunar"],
        "cons": ["Ardışık bağımlılık varsayımı gerekir", "Uzun boşluklarda hata birikir"],
        "reference": "Harvey (1990), Forecasting, Structural Time Series; Shumway & Stoffer (2017)",
        "complexity": "Orta",
        "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
    },
    "27": {
        "id": "27",
        "name": "Kalman Filter",
        "name_tr": "Kalman Filtresi",
        "category": "Zaman Serisi ve Uzamsal",
        "assumption": "MAR",
        "description": (
            "Durum-uzay modeli çerçevesinde Kalman filtresi ve düzleyicisi (smoother), "
            "eksik gözlemler için yayılan beklentileri ve belirsizlik bantlarını hesaplar."
        ),
        "pros": ["Optimal doğrusal tahmin", "Belirsizlik bantları verir", "Dinamik sistemler için ideal"],
        "cons": ["Doğrusal ve Gaussyen varsayım", "Model spesifikasyonu gerekir"],
        "reference": "Kalman (1960), J Basic Eng; Shumway & Stoffer (2017)",
        "complexity": "Yüksek",
        "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
    },
    "28": {
        "id": "28",
        "name": "Measurement Error Models",
        "name_tr": "Ölçüm Hatası Modelleri",
        "category": "Sağlamlık ve Ölçüm Modelleri",
        "assumption": "MAR",
        "description": (
            "Ölçüm hatası ve eksik veri birlikte ele alınır. SIMEX veya regresyon kalibrasyon "
            "yöntemi ile ölçüm hatası düzeltilirken eksik değerler de atanır."
        ),
        "pros": ["Hem hata hem eksikliği yönetir", "Daha doğru parametre tahmini"],
        "cons": ["Model karmaşık", "Hata varyansı bilinmeli veya tahmin edilmeli"],
        "reference": "Carroll et al. (2006), Measurement Error in Nonlinear Models",
        "complexity": "Yüksek",
        "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
    },
    "29": {
        "id": "29",
        "name": "Robust t-Distribution Models",
        "name_tr": "Sağlam t-Dağılımı Modelleri",
        "category": "Sağlamlık ve Ölçüm Modelleri",
        "assumption": "MAR",
        "description": (
            "Normallik yerine çok değişkenli t-dağılımı varsayılır; bu, aykırı değerlere "
            "karşı sağlamlık sağlar. EM/ECME algoritması ile parametre tahmini yapılır."
        ),
        "pros": ["Aykırı değerlere sağlam", "Normal modelin doğal genellemesi"],
        "cons": ["Serbestlik derecesi tahmini gerekir", "ECME implementasyonu karmaşık"],
        "reference": "Liu & Rubin (1995), Biometrika; Little (1988), J Am Stat Assoc",
        "complexity": "Yüksek",
        "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
    },
    "30": {
        "id": "30",
        "name": "Adaptive Robust Estimation",
        "name_tr": "Uyarlanabilir Sağlam Tahmin",
        "category": "Sağlamlık ve Ölçüm Modelleri",
        "assumption": "MAR",
        "description": (
            "Huber M-tahmincisi veya medyan tabanlı uyarlanabilir yöntemlerle eksik değerler, "
            "aykırı değerlerden etkilenmeyen sağlam istatistiklerle atanır."
        ),
        "pros": ["Aykırı değere çok sağlam", "Dağılım varsayımı gevşek"],
        "cons": ["Verimlilik kaybı olabilir", "Uyarlanabilirlik karmaşık"],
        "reference": "Huber (1981), Robust Statistics; Hampel et al. (1986)",
        "complexity": "Orta",
        "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
    },
    "31": {
        "id": "31",
        "name": "Contingency Table Models",
        "name_tr": "Çapraz Tablo Modelleri",
        "category": "Sağlamlık ve Ölçüm Modelleri",
        "assumption": "MAR",
        "description": (
            "Kategorik değişkenler için çapraz tablolardaki eksik değerler, "
            "beklenti-maksimizasyon ile tahmin edilir. Gözlemlenen hücre sıklıkları kullanılır."
        ),
        "pros": ["Kategorik veri için doğal", "Non-parametrik"],
        "cons": ["Sadece kategorik değişkenler", "Büyük tablolarda parametre patlaması"],
        "reference": "Little & Rubin (2020); Fuchs (1982), J Am Stat Assoc",
        "complexity": "Orta",
        "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
    },
    "32": {
        "id": "32",
        "name": "Loglinear Models",
        "name_tr": "Log-Doğrusal Modeller",
        "category": "Sağlamlık ve Ölçüm Modelleri",
        "assumption": "MAR",
        "description": (
            "Çok boyutlu çapraz tablolar için log-doğrusal modeller kullanılarak eksik hücre "
            "frekansları tahmin edilir. Bağımsızlık ve ilişki yapıları modellenir."
        ),
        "pros": ["Karmaşık kategorik yapıları modeller", "Esnek etkileşim terimi"],
        "cons": ["Büyük tablolarda seyrek hücre sorunu", "Yorumlama zor"],
        "reference": "Bishop, Fienberg & Holland (1975); Little & Rubin (2020)",
        "complexity": "Yüksek",
        "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
    },
    "33": {
        "id": "33",
        "name": "General Location Model",
        "name_tr": "Genel Konum Modeli",
        "category": "Sağlamlık ve ölçüm Modelleri",
        "assumption": "MAR",
        "description": (
            "Karma tip veri (hem sürekli hem kategorik) için genel konum modeli kullanılır. "
            "Kategorik değişkenler log-doğrusal, sürekli değişkenler çok değişkenli normal ile modellenir."
        ),
        "pros": ["Karma tip veriyi destekler", "Doğru teorik temel"],
        "cons": ["Parametrik varsayımlar", "Hesaplama yoğun"],
        "reference": "Little & Schluchter (1985), Biometrics; Schafer (1997)",
        "complexity": "Yüksek",
        "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
    },
    "34": {
        "id": "34",
        "name": "Pattern Mixture Models",
        "name_tr": "Örüntü Karışım Modelleri",
        "category": "MNAR ve Duyarlılık",
        "assumption": "MNAR",
        "description": (
            "Eksiklik örüntüsüne göre alt gruplar oluşturulur; her grup için ayrı model kurulur "
            "ve sonuçlar ağırlıklı ortalamayla birleştirilir. Delta parametresi ile duyarlılık analizi yapılır."
        ),
        "pros": ["MNAR için doğrudan model", "Şeffaf varsayım yapısı", "Duyarlılık analizi kolaylığı"],
        "cons": ["Tanımlama kısıtı gerekir", "Küçük örüntü gruplarında güç kaybı"],
        "reference": "Little (1993), J Am Stat Assoc; Molenberghs & Kenward (2007)",
        "complexity": "Yüksek",
        "mcar_ok": False, "mar_ok": True, "mnar_ok": True,
    },
    "35": {
        "id": "35",
        "name": "Selection Models",
        "name_tr": "Seçim Modelleri",
        "category": "MNAR ve Duyarlılık",
        "assumption": "MNAR",
        "description": (
            "Tam veri dağılımı ve eksiklik mekanizması ayrı ama bağlı modeller olarak kurulur. "
            "Heckman seçim modeli en yaygın örnektir."
        ),
        "pros": ["MNAR için teorik çerçeve", "Seçim sürecini modelar"],
        "cons": ["Tanımlanma varsayımlarına hassas", "Güçlü varsayım gerektirir"],
        "reference": "Heckman (1976), Ann Econ Social Meas; Little & Rubin (2020)",
        "complexity": "Yüksek",
        "mcar_ok": False, "mar_ok": True, "mnar_ok": True,
    },
    "36": {
        "id": "36",
        "name": "Shared Parameter Models",
        "name_tr": "Ortak Parametre Modelleri",
        "category": "MNAR ve Duyarlılık",
        "assumption": "MNAR",
        "description": (
            "Veri süreci ve eksiklik sürecinin ortak gizli değişkenlere bağlı olduğu varsayılır. "
            "Boylamsal verinin geri çekilme süreciyle birlikte modellenmesinde yaygındır."
        ),
        "pros": ["Biyomedikal veride güçlü", "Esnek gizli yapı"],
        "cons": ["Model karmaşıklığı yüksek", "Tanımlama zor"],
        "reference": "Wu & Carroll (1988), Biometrics; Follmann & Wu (1995)",
        "complexity": "Çok Yüksek",
        "mcar_ok": False, "mar_ok": False, "mnar_ok": True,
    },
    "37": {
        "id": "37",
        "name": "Sensitivity Analysis",
        "name_tr": "Duyarlılık Analizi",
        "category": "MNAR ve Duyarlılık",
        "assumption": "MNAR",
        "description": (
            "Eksiklik mekanizması hakkındaki varsayımlar sistematik biçimde değiştirilerek "
            "sonuçların ne kadar değiştiği incelenir. Tipping Point ve delta/sigma metodlarını içerir."
        ),
        "pros": ["Varsayım sağlamlığını test eder", "Şeffaflık sağlar"],
        "cons": ["Yorumlama için uzmanlık gerekir", "Tek bir sonuç vermez"],
        "reference": "Rosenbaum & Rubin (1983); Copas & Li (1997), J R Stat Soc B",
        "complexity": "Orta",
        "mcar_ok": False, "mar_ok": True, "mnar_ok": True,
    },
    "38": {
        "id": "38",
        "name": "Bayesian MNAR Models",
        "name_tr": "Bayesian MNAR Modelleri",
        "category": "MNAR ve Duyarlılık",
        "assumption": "MNAR",
        "description": (
            "Eksiklik mekanizmasının MNAR olduğu durumlar için Bayesian model kurulur; "
            "hem veri hem eksiklik süreci için önsel dağılımlar atanır ve MCMC ile örnekleme yapılır."
        ),
        "pros": ["Tam belirsizlik ölçümü", "MNAR modellemeyi destekler"],
        "cons": ["Tanımlama sorunları", "Çok yavaş (MCMC)"],
        "reference": "Daniels & Hogan (2008), Missing Data in Longitudinal Studies; Scharfstein (1999)",
        "complexity": "Çok Yüksek",
        "mcar_ok": False, "mar_ok": False, "mnar_ok": True,
    },
    "39": {
        "id": "39",
        "name": "Propensity Score Weighting (IPW)",
        "name_tr": "Eğilim Skoru Ağırlıklandırma (IPW)",
        "category": "Ağırlıklandırma, Tanı ve Teorik",
        "assumption": "MAR",
        "description": (
            "Lojistik regresyon ile eksiklik eğilim skorları tahmin edilir; gözlemler "
            "eğilim skorlarının tersiyle ağırlıklandırılır (IPTW). Stabilize ağırlıklar da sunulur."
        ),
        "pros": ["Veri silmez", "MAR altında yansızsız", "Genel ve esnek"],
        "cons": ["Aşırı ağırlık problemi", "Propensity model yanlış belirlenirse hatalı"],
        "reference": "Robins et al. (1994), J Am Stat Assoc; Scharfstein et al. (1999)",
        "complexity": "Orta",
        "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
    },
    "40": {
        "id": "40",
        "name": "Poststratification",
        "name_tr": "Sonradan Tabakalama",
        "category": "Ağırlıklandırma, Tanı ve Teorik",
        "assumption": "MAR",
        "description": (
            "Bilinen popülasyon sınıf boyutlarına göre örneklem hücreleri ağırlıklandırılır. "
            "Eksik yanıtlı anket verilerinde yaygın olarak kullanılır."
        ),
        "pros": ["Bilinen nüfus yapısını kullanır", "Basit uygulanabilir"],
        "cons": ["Katagoriler için nüfus bilgisi gerekir", "Sınıf boyutları yanlışsa hatalı"],
        "reference": "Holt & Smith (1979), J R Stat Soc A; Little (1993)",
        "complexity": "Düşük",
        "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
    },
    "41": {
        "id": "41",
        "name": "Raking (IPF)",
        "name_tr": "Raking (Yinelemeli Oransal Uydurma)",
        "category": "Ağırlıklandırma, Tanı ve Teorik",
        "assumption": "MAR",
        "description": (
            "Yinelemeli Oransal Uydurma (IPF/Raking) ile kenar toplamları bilinen bir çapraz tabloyu "
            "uyumlu hale getirmek için ağırlıklar güncellenir. Anket ağırlıklandırmasında standarttır."
        ),
        "pros": ["Çok boyutlu kenar kısıtlarını sağlar", "Yinelemeli ve basit"],
        "cons": ["Yüksek boyutlarda yavaş", "Sıfır hücre problemi"],
        "reference": "Deming & Stephan (1940), Ann Math Stat; Little & Wu (1991)",
        "complexity": "Orta",
        "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
    },
    "42": {
        "id": "42",
        "name": "ANCOVA Missing Data",
        "name_tr": "ANCOVA Eksik Veri",
        "category": "Ağırlıklandırma, Tanı ve Teorik",
        "assumption": "MAR",
        "description": (
            "Kovaryans analizi (ANCOVA) çerçevesinde eksik değerler ele alınır. "
            "Başlangıç değeri kovaryat olarak kullanılırken eksik sonuç değişkeni EM veya MI ile doldurulur."
        ),
        "pros": ["Klinik deneylerde standart", "Kovaryatlar belirsizliği azaltır"],
        "cons": ["Eksik başlangıç değerlerinde daha karmaşık"],
        "reference": "Mallinckrodt et al. (2003), J Biopharm Stat; Carpenter & Kenward (2013)",
        "complexity": "Orta",
        "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
    },
    "43": {
        "id": "43",
        "name": "Yates Method",
        "name_tr": "Yates Yöntemi",
        "category": "Ağırlıklandırma, Tanı ve Teorik",
        "assumption": "MCAR",
        "description": (
            "Yates (1933) tarafından faktöriyel deneylerdeki eksik gözlemler için önerilmiştir. "
            "Eksik hücrenin diğer hücrelerden kestirilerek yerine konması esasına dayanır."
        ),
        "pros": ["Tarihsel olarak önemli", "Faktöriyel tasarımlar için uygun"],
        "cons": ["Yalnızca tasarım bazlı veri için", "Modern yöntemler daha etkin"],
        "reference": "Yates (1933), Empire J Exp Agric; Little & Rubin (2020)",
        "complexity": "Düşük",
        "mcar_ok": True, "mar_ok": False, "mnar_ok": False,
    },
    "44": {
        "id": "44",
        "name": "Coarsened Data Models",
        "name_tr": "Kaba Veri Modelleri",
        "category": "Ağırlıklandırma, Tanı ve Teorik",
        "assumption": "MAR",
        "description": (
            "Veri eksikliğini aralık verisi veya gruplama (kaba veri) olarak çerçeveler. "
            "Kaba-veri-rastgele (CAR) varsayımı altında ML veya Bayesian tahmin yapılır."
        ),
        "pros": ["Kısmi bilgiyi kullanır", "Aralık verisini doğru işler"],
        "cons": ["CAR varsayımı güçlü", "Özel yazılım gerekebilir"],
        "reference": "Heitjan & Rubin (1991), Ann Stat",
        "complexity": "Yüksek",
        "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
    },
    "45": {
        "id": "45",
        "name": "Censoring Models",
        "name_tr": "Sansürleme Modelleri",
        "category": "Ağırlıklandırma, Tanı ve Teorik",
        "assumption": "MAR",
        "description": (
            "Sağ sansürlü veya sol sansürlü veriler için sansür mekanizması "
            "doğrultusunda Tobit modeli veya hayatta kalma analizi çerçevesinde analiz yapılır."
        ),
        "pros": ["Sansür bilgisini kullanır", "Hayatta kalma analizi ile bütünleşik"],
        "cons": ["Dağılım varsayımına duyarlı", "Genel eksiklik için uygun değil"],
        "reference": "Tobin (1958), Econometrica; Cox & Oakes (1984)",
        "complexity": "Orta",
        "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
    },
    "46": {
        "id": "46",
        "name": "MCAR Teorisi ve Testi",
        "name_tr": "MCAR Teorisi ve Little Testi",
        "category": "Ağırlıklandırma, Tanı ve Teorik",
        "assumption": "MCAR",
        "description": (
            "Little (1988) MCAR testi, gözlemlenen değişkenlere koşullu olarak eksiklik "
            "örüntülerinin ortalamaların homojenliğini chi-kare testi ile sınar."
        ),
        "pros": ["MCAR varsayımını formal test eder", "p-değeri ile yorumlanabilir"],
        "cons": ["MAR ile MNAR'ı ayırt etmez", "Büyük n'de hassas"],
        "reference": "Little (1988), J Am Stat Assoc",
        "complexity": "Orta",
        "mcar_ok": True, "mar_ok": False, "mnar_ok": False,
    },
    "47": {
        "id": "47",
        "name": "MAR Analizi",
        "name_tr": "Rastgele Eksiklik Analizi",
        "category": "Ağırlıklandırma, Tanı ve Teorik",
        "assumption": "MAR",
        "description": (
            "MAR (Missing At Random) mekanizmasının değerlendirilmesi için eksiklik "
            "gösterge değişkenleri oluşturulur ve gözlemlenen değişkenlerle ilişkileri "
            "lojistik regresyon ve korelasyon analizi ile incelenir."
        ),
        "pros": ["Eksiklik mekanizmasına içgörü", "Diagnostik amaçlı"],
        "cons": ["Kesin test mümkün değil", "Yorumlama öznel"],
        "reference": "Rubin (1976), Biometrika; Sterne et al. (2009), BMJ",
        "complexity": "Orta",
        "mcar_ok": False, "mar_ok": True, "mnar_ok": False,
    },
    "48": {
        "id": "48",
        "name": "MNAR Analizi",
        "name_tr": "Rastgele Olmayan Eksiklik Analizi",
        "category": "Ağırlıklandırma, Tanı ve Teorik",
        "assumption": "MNAR",
        "description": (
            "MNAR (Missing Not At Random) veri için eksiklik ile eksik değerin kendisi "
            "arasındaki ilişki pattern mixture ve selection model yaklaşımlarıyla araştırılır."
        ),
        "pros": ["MNAR yapıyı teşhis eder", "Seçim modeli ile doğrulama"],
        "cons": ["Kesin teşhis imkansız", "Güçlü model varsayımları"],
        "reference": "Little & Rubin (2020); Schafer & Graham (2002)",
        "complexity": "Yüksek",
        "mcar_ok": False, "mar_ok": False, "mnar_ok": True,
    },
    "49": {
        "id": "49",
        "name": "Latent Variable Models",
        "name_tr": "Gizli Değişken Modelleri",
        "category": "Ağırlıklandırma, Tanı ve Teorik",
        "assumption": "MAR",
        "description": (
            "Gözlemlenemeyen gizli faktörler hem veriyi hem de eksiklik sürecini açıklar. "
            "Faktör analizi, IRT veya yapısal eşitlik modelleri çerçevesinde EM ile tahmin yapılır."
        ),
        "pros": ["Gizli yapıyı modelar", "Psikoloji/eğitim verisinde güçlü"],
        "cons": ["Tanımlama kısıtı gerekir", "Hesaplama yoğun"],
        "reference": "Rubin & Thayer (1982), Psychometrika; Bartholomew et al. (2011)",
        "complexity": "Çok Yüksek",
        "mcar_ok": True, "mar_ok": True, "mnar_ok": False,
    },
}

# ─────────────────────────────────────────────────────────────────────────────
# PARAM_DESCRIPTIONS: Her yöntemin her parametresi için açıklama
# Format: { method_id: { param_key: { "label": ..., "description": ..., "detail": ... } } }
# ─────────────────────────────────────────────────────────────────────────────
PARAM_DESCRIPTIONS = {
    "02": {
        "stat": {
            "label": "İstatistik Türü",
            "description": "Her sütun çifti için hangi istatistiğin hesaplanacağını belirler.",
            "detail": "mean: Pairwise ortalamaları hesaplar. corr: Her (j,k) çifti için yalnızca ikisi de gözlemlenmiş olan satırları kullanarak Pearson korelasyonu hesaplar. Farklı çiftler farklı n kullandığından sonuçlar arasında tutarsızlık oluşabilir.",
        },
    },
    "03": {
        "strategy_numeric": {
            "label": "Sayısal Sütun Stratejisi",
            "description": "Sayısal eksik değerlerin hangi merkezi eğilim ölçüsüyle doldurulacağını seçer.",
            "detail": "mean (ortalama): Tüm gözlemlerin aritmetik ortalamasıyla doldurur. Simetrik dağılımlarda idealdir ancak aykırı değerlere duyarlıdır. median (ortanca): Sıralı veri ortasındaki değerle doldurur, aykırı değerlere karşı daha sağlamdır. Çarpık dağılımlarda tercih edilir.",
        },
        "strategy_cat": {
            "label": "Kategorik Sütun Stratejisi",
            "description": "Kategorik (metin/etiket) eksik değerlerin nasıl doldurulacağını seçer.",
            "detail": "mode: En sık görülen kategori değeriyle doldurur. Dengesiz sınıflarda baskın kategoriyi daha da güçlendirebilir. constant: Tüm eksik hücrelere sabit bir etiket ('Unknown', 'Diğer' vb.) yazar; eksiklerin ayrı bir kategori oluşturmasını sağlar.",
        },
    },
    "04": {
        "group_col": {
            "label": "Gruplama Sütunu",
            "description": "Ortalama hesaplanırken verileri hangi sütuna göre gruplara ayıracağını belirler.",
            "detail": "Boş bırakılırsa sistem en düşük eksikliğe sahip kategorik sütunu otomatik seçer. Örneğin 'cinsiyet' veya 'bölge' gibi bir sütun seçildiğinde, eksik değer her grubun kendi ortalamasıyla doldurulur. Bu, genel ortalama kullanmaya göre MAR mekanizmasını daha iyi yönetir.",
        },
        "strategy": {
            "label": "Atama Stratejisi",
            "description": "Her grup içinde eksik değeri doldurmak için kullanılacak istatistiği seçer.",
            "detail": "mean: Grup ortalaması. Sayısal ve simetrik verilerde uygun. median: Grup ortancası. Aykırı değer içeren gruplarda daha sağlam. mode: En sık değer. Hem sayısal hem de kategorik sütunlarda kullanılabilir.",
        },
    },
    "05": {
        "n_neighbors": {
            "label": "Komşu Sayısı (k)",
            "description": "Donör havuzunu oluşturmak için kaç en yakın komşuya bakılacağını belirler.",
            "detail": "Hot deck atama, eksik gözleme en benzeyen 'donör' gözlemlerin değerini kullanır. k=1: En yakın tek komşunun değeri doğrudan alınır (deterministik). k>1: k komşu arasından rastgele biri seçilir; bu varyansı korur. Büyük k daha az varyans ama potansiyel önyargı, küçük k daha fazla varyans getirir. Genellikle k=5-10 önerilir.",
        },
        "weights": {
            "label": "Ağırlıklandırma",
            "description": "Donör seçiminde komşuların nasıl ağırlıklandırılacağını belirler.",
            "detail": "uniform: Tüm k komşu eşit olasılıkla seçilir. distance: Uzak komşulara düşük, yakın komşulara yüksek seçilme olasılığı verilir (1/mesafe ağırlığı). Veri homojen dağılımlıysa uniform yeterlidir; heterojen yapıda distance daha doğru donörler bulur.",
        },
    },
    "07": {
        "noise_scale": {
            "label": "Gürültü Ölçeği",
            "description": "Regresyon tahminlerine eklenecek rastgele gürültünün büyüklüğünü kontrol eder.",
            "detail": "Stokastik regresyon atama = regresyon tahmini + ε. Burada ε ~ N(0, σ²·noise_scale²). noise_scale=1.0: Artık standart hatayı esas alır (önerilen). noise_scale<1: Daha az değişkenlik, dağılım sıkışır. noise_scale>1: Daha geniş dağılım, varyansı aşırı şişirebilir. Saf regresyon atama varyansı küçültür; bu parametre bunu düzeltir.",
        },
        "random_seed": {
            "label": "Rastgelelik Tohumu",
            "description": "Sonuçların yeniden üretilebilir olması için rastgele sayı üretecini sabitler.",
            "detail": "Aynı seed değeriyle her çalıştırmada aynı atama yapılır. Farklı seed değerleri farklı rastgele gürültüler üretir. Analiz karşılaştırması yaparken sabitleyin; belirsizlik değerlendirmesi için farklı seed'ler deneyin.",
        },
    },
    "08": {
        "M": {
            "label": "Atama Sayısı (M)",
            "description": "Kaç bağımsız tamamlanmış veri seti oluşturulacağını belirler.",
            "detail": "Çoklu atama, M adet tamamlanmış veri seti yaratır. Her biri eksik değerler için farklı tahminler içerir. Sonuçlar Rubin Kuralları ile birleştirilir: M=5-10: Eksiklik <%30 için genellikle yeterli. M=20-50: Yüksek eksiklik oranlarında (>%50) önerilir. M küçükse belirsizlik hafife alınır; büyükse hesaplama yükü artar.",
        },
        "max_iter": {
            "label": "Maksimum İterasyon",
            "description": "MCMC zincirlerinin veya EM döngülerinin en fazla kaç adım çalışacağını sınırlar.",
            "detail": "Her iterasyonda tamamlanmış veriler güncellenir. Az iterasyon: Zincir kararlı duruma ulaşmadan durur (burn-in sorunu). Çok iterasyon: Gereksiz hesaplama. Konverjans yoksa uyarı alırsınız. 10-20 iterasyon çoğu veri için yeterlidir.",
        },
        "random_seed": {
            "label": "Rastgelelik Tohumu",
            "description": "M atama setinin yeniden üretilebilir olmasını sağlar.",
            "detail": "Çoklu atama doğası gereği rastgelelik içerir. Seed sabitlenirse aynı M set tekrar oluşturulabilir. Raporlama ve yayın için seed'i kaydedin.",
        },
    },
    "09": {
        "max_iter": {
            "label": "Maksimum İterasyon",
            "description": "EM algoritmasının kaç E-M adımı çalışacağını sınırlar.",
            "detail": "EM her adımda iki iş yapar: E-adımı: Eksik değerlerin beklentisini hesapla. M-adımı: Parametreleri güncelle. Algoritma log-olabilirliği artırır ve konverjans garantilidir. Basit verilerde 20-50 iterasyon yeter; karmaşık yapılarda 200+ gerekebilir.",
        },
        "tol": {
            "label": "Konverjans Toleransı",
            "description": "İki ardışık iterasyon arasında log-olabilirlik değişimi bu eşiğin altına inince algoritma durur.",
            "detail": "tol=1e-4: Standart seçim. Küçük tol (1e-6): Daha hassas ama daha yavaş. Büyük tol (1e-2): Hızlı ama erken durabilir. Konverjans sağlanmadan max_iter'e ulaşılırsa uyarı alınır; max_iter artırın ya da tol gevşetin.",
        },
    },
    "10": {
        "max_iter": {
            "label": "Maksimum İterasyon",
            "description": "FIML optimizasyonunun kaç adım çalışacağını sınırlar.",
            "detail": "FIML, tüm gözlemlenmiş verinin ortak log-olabilirliğini doğrudan maksimize eder. Her gözlem kendi gözlemlenmiş sütunlarına göre katkıda bulunur. Optimizasyon genellikle Newton-Raphson veya gradient descent ile yapılır.",
        },
        "tol": {
            "label": "Konverjans Toleransı",
            "description": "Parametre değişiminin bu eşiğin altına inmesi konverjans sinyalidir.",
            "detail": "FIML'de tolerans, log-olabilirlik artışı yerine parametre değişim normuna uygulanabilir. Standart 1e-4 çoğu veri için yeterlidir.",
        },
    },
    "11": {
        "n_draws": {
            "label": "Örneklem Sayısı",
            "description": "Posterior dağılımdan kaç MCMC örneği alınacağını belirler.",
            "detail": "Bayesian model, eksik değerler için tam bir posterior dağılım oluşturur. n_draws büyükse posterior daha doğru tahmin edilir ama işlem yavaşlar. Genellikle n_draws=500-2000 yeterlidir. Örneklerin bağımsızlığı için burn-in atılır.",
        },
        "n_tune": {
            "label": "Ayarlama Adımı",
            "description": "MCMC zincirinin 'ısınma' (warm-up) aşamasında atılacak adım sayısıdır.",
            "detail": "İlk n_tune adım analizden dışlanır (burn-in). Bu adımlarda örnekleyici parametrelerini ayarlar. Karmaşık modellerde n_tune büyük olmalı (500+). n_tune yetersizse zincir kararlı duruma ulaşamaz.",
        },
        "chains": {
            "label": "Zincir Sayısı",
            "description": "Paralel çalıştırılacak bağımsız MCMC zinciri sayısıdır.",
            "detail": "Birden fazla zincir, konverjans tanılaması için Gelman-Rubin istatistiği (R̂) hesaplamaya olanak tanır. chains=2-4 standarttır. R̂ ≈ 1.0 ise zincirler aynı dağılıma ulaşmıştır.",
        },
        "target_accept": {
            "label": "Hedef Kabul Oranı",
            "description": "NUTS örnekleyicisinin hedeflediği Metropolis-Hastings kabul oranı.",
            "detail": "0.8 (varsayılan): Standart önerim. Düşük değer (<0.6): Büyük adımlar, düşük kabul, verimsiz keşif. Yüksek değer (>0.95): Çok küçük adımlar, yavaş hareket. 0.65-0.85 aralığı genellikle optimal.",
        },
    },
    "12": {
        "n_iter": {
            "label": "İterasyon Sayısı",
            "description": "Gibbs örnekleyicisinin toplam döngü sayısıdır.",
            "detail": "Her iterasyonda her değişken sırayla diğerlerinin koşullu dağılımından örneklenir: p(Y_j^{mis} | Y_{-j}, θ). Burn-in atıldıktan sonra kalan örnekler atama için kullanılır.",
        },
        "burn_in": {
            "label": "Burn-in Adımı",
            "description": "Başlangıç değerlerinin etkisini atmak için atılacak iterasyon sayısıdır.",
            "detail": "İlk burn_in iterasyon sonuçlara dahil edilmez. Zincirin başlangıç değerine bağımlılığını kaldırır. Genellikle toplam n_iter'in %20-50'si burn-in olarak ayarlanır.",
        },
        "random_seed": {
            "label": "Rastgelelik Tohumu",
            "description": "Örneklemenin yeniden üretilebilir olmasını sağlar.",
            "detail": "Aynı seed ile aynı Gibbs zinciri oluşturulur. Farklı seed'ler farklı atama setleri üretir; belirsizlik değerlendirmesi için kullanılabilir.",
        },
    },
    "13": {
        "n_cycles": {
            "label": "Döngü Sayısı",
            "description": "I-adımı (Imputation) ve P-adımı (Posterior) çiftlerinin kaç kez tekrarlanacağıdır.",
            "detail": "Veri büyütme algoritması şu döngüyü çalıştırır: I-adım: θ sabitken Y_mis ~ p(Y_mis|Y_obs, θ). P-adım: Y_mis sabitken θ ~ p(θ|Y_obs, Y_mis). Her döngü bir MCMC adımına eşdeğerdir.",
        },
        "burn_in": {
            "label": "Burn-in Adımı",
            "description": "Kararlı duruma ulaşmadan önce atılacak döngü sayısıdır.",
            "detail": "İlk burn_in döngü analiz dışı tutulur. Başlangıç θ değerinden bağımsızlığı sağlar.",
        },
        "random_seed": {
            "label": "Rastgelelik Tohumu",
            "description": "Sonuçların tekrarlanabilirliği için tohum değeri.",
            "detail": "Farklı seed değerleri farklı posterior örnekleri üretir.",
        },
    },
    "14": {
        "stochastic": {
            "label": "Stokastik Atama",
            "description": "Regresyon tahminlerine rastgele hata terimi eklenip eklenmeyeceğini belirler.",
            "detail": "False: Deterministik — eksik değer doğrudan regresyon tahmini olur. Bu varyansı küçültür. True: Stokastik — tahmine artık hata eklenir. Bu varyans yapısını korur ve belirsizliği daha iyi yansıtır. Çoklu atama veya bootstrap ile birlikte kullanılacaksa True tercih edin.",
        },
    },
    "15": {
        "n_draws": {
            "label": "Örneklem Sayısı",
            "description": "Posterior dağılımdan kaç atama seti oluşturulacağını belirler.",
            "detail": "MVN modeli, gözlemlenmiş veriyi kullanarak μ ve Σ'nın posterior dağılımını tahmin eder. Her draw farklı bir (μ, Σ) değeri ve buna bağlı farklı atamalar üretir. Büyük n_draws belirsizliği daha iyi örnekler.",
        },
        "random_seed": {
            "label": "Rastgelelik Tohumu",
            "description": "Örneklemenin tekrarlanabilirliğini sağlar.",
            "detail": "Sabit seed ile her çalıştırmada aynı posterior örnek dizisi elde edilir.",
        },
    },
    "17": {
        "max_iter": {
            "label": "Maksimum İterasyon",
            "description": "ECM'nin E ve CM adımlarının toplam kaç kez çalışacağını sınırlar.",
            "detail": "ECM (Expectation Conditional Maximization), M adımını koşullu maksimizasyon alt adımlarına böler. Her CM alt adımı bir parametre grubunu günceller. Standart EM'den daha yavaş yakınsayabilir ama her adım daha ucuzdur.",
        },
        "tol": {
            "label": "Konverjans Toleransı",
            "description": "Art arda iki iterasyondaki log-olabilirlik farkı bu değerin altına inince durur.",
            "detail": "ECM'de konverjans, EM gibi monoton olarak garanti altındadır. 1e-4 standart seçimdir.",
        },
    },
    "18": {
        "max_iter": {
            "label": "Maksimum İterasyon",
            "description": "ECME optimizasyon döngüsünün maksimum adım sayısı.",
            "detail": "ECME (Expectation Conditional Maximization Either), bazı CM adımlarını tam marjinal log-olabilirlik üzerinde yapar. t-dağılımı için normal EM'den genellikle daha hızlı yakınsır.",
        },
        "nu": {
            "label": "Serbestlik Derecesi (ν)",
            "description": "t-dağılımının kuyruk kalınlığını kontrol eden serbestlik derecesi parametresidir.",
            "detail": "Küçük ν (ör. 3-5): Kalın kuyruklar, aykırı değerlere dayanıklı. Büyük ν (ör. >30): Normal dağılıma yaklaşır. ν→∞: Tam normal dağılım. Verinin aykırı değer içerdiğini düşünüyorsanız ν=4-7 başlangıç için iyidir.",
        },
        "tol": {
            "label": "Konverjans Toleransı",
            "description": "Durdurma kriteri için eşik değeri.",
            "detail": "Log-olabilirlik artışı tol'dan küçükse konverjans sağlanmış kabul edilir.",
        },
    },
    "19": {
        "max_iter": {
            "label": "Maksimum İterasyon",
            "description": "PX-EM algoritmasının maksimum döngü sayısı.",
            "detail": "PX-EM (Parameter Expansion EM), genişletilmiş parametre uzayında EM çalıştırarak yakınsama hızını artırır. Standart EM ile aynı sonuca ulaşır ama genellikle daha az iterasyonda.",
        },
        "tol": {
            "label": "Konverjans Toleransı",
            "description": "Durdurma eşiği.",
            "detail": "1e-4 tipik seçimdir.",
        },
        "alpha": {
            "label": "Genişleme Faktörü (α)",
            "description": "Parametre uzayı genişletme oranını kontrol eder.",
            "detail": "α=1: Standart EM ile eşdeğer. α>1: Daha agresif genişletme, hızlı yakınsama ama sayısal kararsızlık riski. α=1.0-2.0 aralığı güvenlidir.",
        },
    },
    "20": {
        "B": {
            "label": "Bootstrap Tekrarı (B)",
            "description": "Kaç bootstrap örneklemesi yapılacağını belirler.",
            "detail": "Her bootstrap tekrarında veriden n satır yenileme örneklemesi çekilir ve istatistik yeniden hesaplanır. B=200: Kaba tahmin için yeterli. B=1000: Güven aralıkları için standart. B=5000+: Yüzde bootstrapı veya pivot yöntemler için.",
        },
        "random_seed": {
            "label": "Rastgelelik Tohumu",
            "description": "Bootstrap örneklemelerinin tekrarlanabilirliği için tohum.",
            "detail": "Aynı seed ile aynı B bootstrap seti oluşturulur.",
        },
    },
    "21": {
        "max_rows": {
            "label": "Maksimum Satır Sayısı",
            "description": "Jackknife hesaplamasının uygulanacağı maksimum gözlem sayısı.",
            "detail": "Jackknife her seferinde bir gözlemi çıkarıp istatistiği yeniden hesaplar (leave-one-out). n büyükse bu n adet hesaplama gerektirir ve yavaş olabilir. max_rows ile hesaplama sınırlandırılır; büyük veride alt örneklem üzerinde çalışır.",
        },
    },
    "22": {
        "M": {
            "label": "Atama Sayısı (M)",
            "description": "MICE'ın oluşturacağı bağımsız tamamlanmış veri seti sayısı.",
            "detail": "MICE her sütunu kendi koşullu dağılımından sırayla örnekler ve bunu M kez tekrarlar. Rubin Kuralları ile birleştirilmiş son tahmin: β̄ = (1/M)Σβ_m. Eksiklik <%20: M=5 yeterli. %20-50: M=10-20. >%50: M=50+.",
        },
        "max_iter": {
            "label": "Maksimum İterasyon",
            "description": "Her atama seti için MICE döngüsünün kaç geçiş yapacağını belirler.",
            "detail": "MICE her döngüde tüm eksik sütunları sırayla günceller. İlk birkaç geçiş başlangıç değerlerine bağlıdır (burn-in etkisi). Genellikle 5-10 iterasyon sonra zincir kararlı duruma ulaşır.",
        },
        "random_seed": {
            "label": "Rastgelelik Tohumu",
            "description": "M atama setinin yeniden üretilebilirliği için tohum.",
            "detail": "Aynı seed ile aynı M atama seti tekrar oluşturulabilir.",
        },
    },
    "23": {
        "target_col": {
            "label": "Hedef Sütun",
            "description": "Regresyon modelinde bağımlı değişken (Y) olarak kullanılacak sütun adı.",
            "detail": "Boş bırakılırsa sistem eksiklik oranı en yüksek sayısal sütunu seçer. Bu sütun hem gözlemlenmiş hem de eksik değerlere sahip olmalıdır. Diğer sütunlar kovaryat (X) olarak regresyona girer.",
        },
        "max_iter": {
            "label": "Maksimum İterasyon",
            "description": "EM tabanlı parametre tahmini için iterasyon sınırı.",
            "detail": "Model eksik kovaryatları EM ile tahmin eder. Her iterasyonda β ve σ² güncellenir. Konverjans 1e-4 toleransla kontrol edilir.",
        },
    },
    "24": {
        "target_col": {
            "label": "Hedef Sütun (İkili Sonuç)",
            "description": "Lojistik regresyonun bağımlı değişkeni; 0/1 değerleri içermeli.",
            "detail": "Bu sütun ikili (binary) olmalıdır. Eksik değerler EM algoritmasıyla, diğer değişkenlerin koşullu dağılımına göre tahmin edilir.",
        },
        "max_iter_em": {
            "label": "EM Maksimum İterasyon",
            "description": "EM döngüsünün en fazla kaç adım çalışacağını belirler.",
            "detail": "Her E-adımda eksik değerlerin posterior dağılımı hesaplanır. Her M-adımda lojistik regresyon parametreleri güncellenir.",
        },
        "C": {
            "label": "Düzenlileştirme Parametresi (C)",
            "description": "L2 (Ridge) düzenlileştirme kuvvetini kontrol eder; büyük C = zayıf düzenlileştirme.",
            "detail": "C = 1/λ olarak düşünebilirsiniz. Küçük C (ör. 0.01): Güçlü düzenlileştirme, katsayılar sıfıra yaklaşır, aşırı uyumu önler. Büyük C (ör. 100): Zayıf düzenlileştirme, veriye daha yakın fit. Varsayılan C=1.0 çoğu durumda makul başlangıç noktasıdır.",
        },
    },
    "25": {
        "method": {
            "label": "Atama Yöntemi",
            "description": "Boylamsal/tekrarlı ölçüm verisinde eksik değerlerin nasıl doldurulacağını seçer.",
            "detail": "locf (Last Observation Carried Forward): Son gözlenen değer ileri taşınır. Klinik çalışmalarda yaygındır. nocb (Next Observation Carried Backward): Sonraki gözlem geriye taşınır. interpolate: Doğrusal interpolasyon, iki komşu değerin ağırlıklı ortalaması. mixed: Karışık etkiler modeli (rastsal etkili panel regresyon) kullanır.",
        },
        "id_col": {
            "label": "Birey/Grup ID Sütunu",
            "description": "Her bireyi veya grubu tanımlayan sütun adı.",
            "detail": "Boylamsal veride her satır bir bireyin bir zaman noktasındaki ölçümüdür. id_col bu bireyleri birbirinden ayırır. Boş bırakılırsa sistem ilk sütunu dener.",
        },
        "time_col": {
            "label": "Zaman Sütunu",
            "description": "Ölçüm zamanını belirten sütun adı.",
            "detail": "Sayısal (1,2,3...) veya tarih-saat formatında olabilir. LOCF ve interpolasyon için zaman sıralaması kritiktir.",
        },
    },
    "26": {
        "method": {
            "label": "Zaman Serisi Yöntemi",
            "description": "Tek değişkenli zaman serisindeki eksik değerleri doldurmak için kullanılacak yöntemi seçer.",
            "detail": "linear: Doğrusal interpolasyon — iki komşu arasında doğru çizer. time: Zaman indeksini dikkate alarak ağırlıklı interpolasyon. spline: Kübik spline eğrisi, pürüzsüz geçişler için idealdir. polynomial: Polinom interpolasyonu. ffill: İleri doldur (LOCF). bfill: Geri doldur (NOCB).",
        },
        "order": {
            "label": "Polinom/Spline Derecesi",
            "description": "Spline veya polinom yöntemlerinde eğrinin kaçıncı dereceden olacağını belirler.",
            "detail": "Yalnızca method='spline' veya 'polynomial' seçildiğinde aktiftir. order=2: Karesel (quadratic). order=3: Kübik (en yaygın spline). order=1: Doğrusal (linear ile eşdeğer). Yüksek derece overfitting riski taşır.",
        },
    },
    "27": {
        "target_col": {
            "label": "Hedef Sütun",
            "description": "Kalman filtresinin uygulanacağı zaman serisi sütununun adı.",
            "detail": "Boş bırakılırsa en fazla eksik içeren sayısal sütun seçilir. Kalman filtresi durum-uzay modeli kurar: x_{t+1} = x_t + w_t (geçiş), y_t = x_t + v_t (gözlem). Eksik y_t değerleri posterior tahminle doldurulur.",
        },
        "transition_var": {
            "label": "Geçiş Gürültüsü Varyansı (Q)",
            "description": "Durumun zaman içinde ne kadar değişeceğini modelleyen süreç gürültüsü varyansı.",
            "detail": "Büyük Q: Seri hızlı değişiyor varsayımı, atama daha esnek. Küçük Q: Seri kararlı varsayımı, atama komşulara daha yakın. İdeal değer veri görünümüne göre ayarlanmalıdır.",
        },
        "observation_var": {
            "label": "Gözlem Gürültüsü Varyansı (R)",
            "description": "Ölçüm cihazının veya gözlem sürecinin hata varyansı.",
            "detail": "Büyük R: Ölçümler güvenilmez, filtre daha az güncellenir. Küçük R: Ölçümler güvenilir, filtre gözleme daha yakın takip eder. Q/R oranı Kalman kazancını (K) belirler.",
        },
    },
    "28": {
        "sigma_u": {
            "label": "Ölçüm Hatası Std. Sapması (σ_u)",
            "description": "Bağımsız değişkendeki ölçüm hatası (klasik hata modeli) standart sapması.",
            "detail": "Klasik ölçüm hatası modeli: X*_i = X_i + u_i, u_i ~ N(0, σ_u²). σ_u büyükse regresyon katsayıları şiddetle attenuation yanlılığına uğrar. SIMEX veya RC yöntemi bu yanlılığı düzeltir.",
        },
        "max_iter": {
            "label": "Maksimum İterasyon",
            "description": "Hata düzeltme algoritmasının döngü sınırı.",
            "detail": "SIMEX için: Her iterasyonda yapay hata eklenerek yanlılık eğrisi çıkarılır ve gerçeğe ekstrapolasyon yapılır.",
        },
    },
    "29": {
        "nu": {
            "label": "Serbestlik Derecesi (ν)",
            "description": "t-dağılımının kuyruk kalınlığı parametresi; aykırı değer toleransını ayarlar.",
            "detail": "ν=1: Cauchy dağılımı (çok kalın kuyruk). ν=3-5: Hafif-orta aykırı değer. ν=10-30: Normal dağılıma yakın. ν→∞: Tam normal. Verideki aykırı değer yoğunluğuna göre seçin.",
        },
        "max_iter": {
            "label": "Maksimum İterasyon",
            "description": "EM algoritmasının maksimum adım sayısı.",
            "detail": "t-dağılımı ile EM: W-ağırlıklı IRLS (Iteratively Reweighted Least Squares). Aykırı değerler düşük ağırlık alır.",
        },
        "tol": {
            "label": "Konverjans Toleransı",
            "description": "Log-olabilirlik değişimi bu eşiğin altına inince algoritma durur.",
            "detail": "1e-4 standart. Hassas analiz için 1e-6 kullanın.",
        },
    },
    "30": {
        "estimator": {
            "label": "Sağlam Tahminleyici Tipi",
            "description": "Kullanılacak sağlam tahminleyiciyi seçer.",
            "detail": "huber: Huber M-tahmincisi — küçük artıklar için L2, büyük artıklar için L1 kaybı kullanır. bisquare: Tukey bisquare — belirli eşiğin ötesindeki artıkları tamamen ağırlıksız bırakır (redescending). median: MAD tabanlı sağlam merkez tahmini.",
        },
        "k": {
            "label": "Huber/Bisquare Eşiği",
            "description": "Artığın hangi noktadan itibaren ağırlık kaybetmeye başlayacağını belirler.",
            "detail": "Huber için k=1.345 (teorik olarak %95 Gaussian verimlilik). Bisquare için k=4.685 standart. Küçük k: Çok sağlam ama verimsiz. Büyük k: Normal OLS'ye yaklaşır.",
        },
    },
    "31": {
        "strategy": {
            "label": "Doldurma Stratejisi",
            "description": "Kategorik çapraz tablodaki eksik hücrelerin nasıl doldurulacağını seçer.",
            "detail": "mode: Her kategorinin en sık değeriyle doldurur. proportional: Gözlemlenen sütun oranlarına göre olasılıksal atama yapar. conditional: İki kategorik değişken arasındaki koşullu dağılımı kullanır.",
        },
    },
    "32": {
        "max_iter": {
            "label": "Maksimum İterasyon",
            "description": "Log-doğrusal model uyumu için iterasyon sınırı.",
            "detail": "IPF (Iterative Proportional Fitting) algoritması kullanılır. Her iterasyonda frekans tablosunun bir boyutu marjinal toplamlarla uyumlu hale getirilir.",
        },
        "tol": {
            "label": "Konverjans Toleransı",
            "description": "IPF'nin durdurma kriteri.",
            "detail": "Ardışık iki iterasyon arasındaki hücre frekansı değişimi tol'dan küçükse durulur.",
        },
    },
    "33": {
        "max_iter": {
            "label": "Maksimum İterasyon",
            "description": "Genel konum modelinin EM döngüsü için maksimum adım sayısı.",
            "detail": "Genel konum modeli hem sayısal hem kategorik değişkenleri ortak dağılımda modeller. EM her iterasyonda karma tip eksik değerleri günceller.",
        },
    },
    "34": {
        "delta": {
            "label": "Delta (Duyarlılık Kaydırma)",
            "description": "Eksik değerlerin, gözlemlenmiş örüntüden ne kadar farklı olabileceğini simüle eden kaydırma miktarı.",
            "detail": "Pattern mixture modeli, her eksiklik örüntüsü için ayrı bir alt model kurar. delta=0: MAR varsayımı. delta>0: Eksik değerler gözlemlenenlerden bu kadar büyük. delta<0: Eksik değerler daha küçük. Farklı delta değerleriyle sonuçların ne kadar değiştiğini görerek MNAR duyarlılığını test edin.",
        },
        "target_col": {
            "label": "Hedef Sütun",
            "description": "Pattern mixture modelinin uygulanacağı birincil sütun.",
            "detail": "Boş bırakılırsa en fazla eksik içeren sayısal sütun seçilir.",
        },
    },
    "35": {
        "target_col": {
            "label": "Sonuç Sütunu",
            "description": "Seçim modelinin bağımlı değişkeni (Y); gözlemlenme süreciyle ilişkili sütun.",
            "detail": "Seçim modeli iki denklem kurar: Y = Xβ + ε (sonuç denklemi), R = Zγ + u (seçim denklemi). ε ve u korelasyonlu olduğundan sıradan regresyon yanlıdır. Heckman iki-adım veya tam ML ile düzeltilir.",
        },
    },
    "36": {
        "latent_dim": {
            "label": "Gizli Boyut Sayısı",
            "description": "Ortak gizli değişken modelinin boyutsallığı.",
            "detail": "Ortak parametre modeli, hem Y hem de R'yı açıklayan gizli b_i değişkeni varsayar. latent_dim=1: Tek bir gizli faktör. Büyük latent_dim: Daha esnek ama daha az kararlı tahmin.",
        },
        "max_iter": {
            "label": "Maksimum İterasyon",
            "description": "EM döngüsünün maksimum adım sayısı.",
            "detail": "Her iterasyonda gizli değişkenin posterior dağılımı ve model parametreleri güncellenir.",
        },
    },
    "37": {
        "delta_range": {
            "label": "Delta Aralığı",
            "description": "Tipping point analizinde taranacak MNAR kaydırma aralığı.",
            "detail": "Duyarlılık analizi δ kaydırmasını tarar: Y_mis = Y_mar + δ. Örneğin delta_range=2.0 ise δ ∈ [-2, +2] aralığında n_steps nokta taranır. Sonucun hangi δ değerinde tersine döndüğü 'tipping point'tir.",
        },
        "n_steps": {
            "label": "Tarama Adımı",
            "description": "Delta aralığında kaç farklı noktada analiz yapılacağını belirler.",
            "detail": "n_steps=50: 50 farklı δ değerinde model çalıştırılır. Sonuç eğrisi çizilir; kırılma noktası görselleştirilir.",
        },
    },
    "38": {
        "n_samples": {
            "label": "MCMC Örneklem Sayısı",
            "description": "Bayesian MNAR modelinin posterior dağılımdan kaç örnek alacağı.",
            "detail": "Büyük n_samples daha güvenilir posterior tahmin eder ama daha yavaştır. 500-2000 çoğu analiz için yeterlidir.",
        },
        "mnar_shift": {
            "label": "MNAR Kaydırma Büyüklüğü",
            "description": "Eksik değerlerin gözlemlenmiş değerlerden sistematik farkını modelleyen prior ölçeği.",
            "detail": "mnar_shift=0: MAR varsayımı. mnar_shift>0: Eksik değerler gözlemlenenlerden bu kadar daha büyük. Negatif değer daha küçük. Uzman bilgisine dayanarak belirlenmeli.",
        },
    },
    "39": {
        "target_col": {
            "label": "Sonuç Sütunu",
            "description": "IPW ağırlıklarının uygulanacağı analiz değişkeni.",
            "detail": "IPW, her gözleme 1/P(R=1|X) ağırlığı verir. Eksik olma olasılığı düşük gözlemler daha az temsil edilir, yüksek olanlar daha çok ağırlık alır. Böylece seçim yanlılığı giderilir.",
        },
        "stabilize": {
            "label": "Ağırlık Stabilizasyonu",
            "description": "Aşırı büyük IPW ağırlıklarını sınırlandırır.",
            "detail": "True: Stabilize IPW kullanır — w = P(R=1) / P(R=1|X). Bu ağırlıkları 1 civarında tutar. False: Ham IPW ağırlıkları kullanılır; uç değerler büyük varyansa yol açabilir.",
        },
        "trim_quantile": {
            "label": "Kırpma Yüzdesi",
            "description": "En uç ağırlıkların hangi yüzdeden kırpılacağını belirler.",
            "detail": "0.99: En büyük %1 ağırlık 99. persentil değerine çekilir. Büyük ağırlıklar IPW varyansını şişirir. Kırpma küçük yanlılık karşılığında büyük varyans düşüşü sağlar.",
        },
    },
    "40": {
        "strata_col": {
            "label": "Tabaka Sütunu",
            "description": "Popülasyonu tabakalara bölmek için kullanılacak kategorik sütun.",
            "detail": "Her tabaka için örneklem ağırlığı = (popülasyon oranı) / (örneklem oranı) formülüyle hesaplanır. Eksik değerler kendi tabakası içindeki ağırlıklı ortalamaya göre doldurulur.",
        },
    },
    "41": {
        "max_iter": {
            "label": "Maksimum İterasyon",
            "description": "Raking (yinelemeli orantılı uydurma) algoritmasının döngü sınırı.",
            "detail": "Her iterasyonda ağırlıklar bir boyut için marjinal toplamlarla uyumlu hale getirilir, ardından diğer boyutlar için tekrar edilir. Konverjans garantilidir.",
        },
        "tol": {
            "label": "Konverjans Toleransı",
            "description": "Raking'in durdurma kriteri.",
            "detail": "Ağırlıkların iterasyonlar arası değişimi tol'dan küçükse konverjans kabul edilir.",
        },
    },
    "42": {
        "outcome_col": {
            "label": "Sonuç Sütunu",
            "description": "ANCOVA modelinde bağımlı değişken olarak kullanılacak sütun.",
            "detail": "ANCOVA, kovaryatları kontrol altında tutarak gruplar arası ortalama farkı tahmin eder. Eksik sonuç değerleri kovaryatlardan regresyonla tahmin edilir.",
        },
        "max_iter": {
            "label": "Maksimum İterasyon",
            "description": "EM tabanlı parametre tahmini için iterasyon sınırı.",
            "detail": "Kovaryatlarda da eksiklik varsa EM ile beraber çözülür.",
        },
    },
    "43": {
        "factor_col": {
            "label": "Faktör Sütunu",
            "description": "Yates yönteminde eksik hücrenin ait olduğu faktörü tanımlayan sütun.",
            "detail": "Yates (1933) yöntemi dengeli olmayan faktöriyel tasarımlar için geliştirilmiştir. Eksik hücre sayısı az olmalıdır (1-2 gözlem).",
        },
        "block_col": {
            "label": "Blok Sütunu",
            "description": "Blok etkisini tanımlayan sütun (randomize blok tasarımı için).",
            "detail": "Boş bırakılırsa tek yönlü faktöriyel tasarım varsayılır.",
        },
    },
    "44": {
        "method": {
            "label": "Aralık Atama Yöntemi",
            "description": "Kaba/aralıklı ölçüm verisi için atama stratejisi.",
            "detail": "midpoint: Gözlem aralığının orta noktasını atar. random: Aralık içinden düzgün dağılımla rastgele değer seçer. regression: Diğer değişkenlerden regresyonla tahmin eder, ancak aralık kısıtını korur.",
        },
        "interval_width": {
            "label": "Aralık Genişliği",
            "description": "Ölçüm hassasiyeti veya gruplandırma aralığının genişliği.",
            "detail": "Veri 5'er gruplu kaydedildiyse interval_width=5. Sansürlü gözlemlerde bu değer ölçümün hassasiyet sınırını gösterir.",
        },
    },
    "45": {
        "censor_type": {
            "label": "Sansür Tipi",
            "description": "Eksik değerlerin hangi tür sansüre tabi olduğunu belirler.",
            "detail": "left: Sol sansür — değer belirli bir eşiğin altında. right: Sağ sansür — değer eşiğin üstünde (en yaygın, örn. hayatta kalma süresi). interval: İki eşik arasında bilinmez.",
        },
        "censor_limit": {
            "label": "Sansür Sınırı",
            "description": "Sansürün gerçekleştiği eşik değeri.",
            "detail": "right sansür için: Bu değerin üzerindeki gözlemler sansürlüdür. Tobit modeli bu değeri kullanarak gerçek dağılımı tahmin eder.",
        },
    },
    "48": {
        "delta": {
            "label": "MNAR Kaydırma (δ)",
            "description": "Eksik değerlerin gözlemlenenlerden ne kadar sapabileceğini simüle eden parametredir.",
            "detail": "δ=0: MAR varsayımı. δ>0: Eksik değerler sistematik olarak daha büyük (örn. hasta grubunda ağrı skoru daha yüksek ama raporlanmıyor). Negatif δ tersi. Farklı δ değerleriyle sonuçların nasıl değiştiğini incelemelisiniz.",
        },
    },
    "49": {
        "n_factors": {
            "label": "Faktör Sayısı",
            "description": "Gizli faktör analizinde kaç latent faktör çıkarılacağını belirler.",
            "detail": "Her faktör birden fazla sütunun ortak varyansını açıklar. Az faktör: Veri özeti iyi ama bilgi kaybı yüksek. Çok faktör: Aşırı parametreli, kararsız. Scree testi veya paralel analiz ile optimal sayı belirlenebilir.",
        },
        "max_iter": {
            "label": "Maksimum İterasyon",
            "description": "Faktör analizi EM döngüsünün maksimum adım sayısı.",
            "detail": "Her iterasyonda faktör yüklemeleri ve gizli değişken posteriorlari güncellenir.",
        },
        "rotation": {
            "label": "Rotasyon Yöntemi",
            "description": "Faktör yüklemelerinin yorumlanabilirliği için döndürme stratejisi.",
            "detail": "none: Döndürme yok, ham faktörler. varimax: Ortogonal döndürme — her değişkenin yalnızca bir faktörde yüksek yüklendiği yapı hedeflenir. promax: Çapraz yüklenmeye izin veren oblique döndürme. Yorumlama kolaylığı için varimax çoğunlukla tercih edilir.",
        },
    },
}

