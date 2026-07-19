from fastapi import FastAPI, Depends, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from sqlmodel import SQLModel, Field, Session, create_engine
from datetime import datetime
from typing import Optional
from contextlib import asynccontextmanager
import smtplib
from email.mime.text import MIMEText
from email.header import Header

# ==========================================
# 🎁 إعدادات الإشعارات المجانية عبر الإيميل الفوري
# ==========================================
MY_EMAIL = "mostafaalmansi7@gmail.com" 
MY_APP_PASSWORD = "aasw yzon vpci mqog" 
RECEIVER_EMAIL = "mostafaalmansi7@gmail.com" 

# ==========================================
# ⚙️ إعدادات السيرفر وقاعدة البيانات
# ==========================================
sqlite_file_name = "fixpro_maintenance.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"
connect_args = {"check_same_thread": False}
engine = create_engine(sqlite_url, connect_args=connect_args)

@asynccontextmanager
async def lifespan(app: FastAPI):
    SQLModel.metadata.create_all(engine)
    yield

app = FastAPI(title="مركز فجر الإسلام - نظام الحجز الذكي", lifespan=lifespan)

# ربط ملفات المجلد الحالي محلياً لقراءة صورة اللوجو
app.mount("/static", StaticFiles(directory="."), name="static")

class MaintenanceRequest(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    customer_name: str
    customer_phone: str
    device_brand: str
    device_model: str
    issue_description: str
    preferred_date: str
    delivery_method: str
    status: str = Field(default="pending")
    created_at: datetime = Field(default_factory=datetime.utcnow)

def get_session():
    with Session(engine) as session:
        yield session

# ==========================================
# ⚡ دالة إرسال الإشعار الفوري والصامت للموبايل
# ==========================================
def send_instant_email_notification(request: MaintenanceRequest):
    try:
        delivery_str = "في المحل 🏬" if request.delivery_method == "shop" else "مندوب للمنزل 🚚"
        
        message_body = (
            f" طلب حجز صيانة جديد تلقائي من نظام فجر الإسلام!\n\n"
            f"👤 اسم العميل: {request.customer_name}\n"
            f"📞 هاتف العميل: {request.customer_phone}\n"
            f"📱 الجهاز: {request.device_brand} {request.device_model}\n"
            f"🛠️ العطل المذكور: {request.issue_description}\n"
            f"🗓️ الموعد المفضل: {request.preferred_date}\n"
            f"📦 طريقة الاستلام: {delivery_str}"
        )
        
        msg = MIMEText(message_body, 'plain', 'utf-8')
        msg['Subject'] = Header(f"🚨 طلب صيانة جديد - {request.customer_name}", 'utf-8')
        msg['From'] = MY_EMAIL
        msg['To'] = RECEIVER_EMAIL

        server = smtplib.SMTP_SSL('smtp.gmail.com', 465)
        server.login(MY_EMAIL, MY_APP_PASSWORD)
        server.sendmail(MY_EMAIL, [RECEIVER_EMAIL], msg.as_string())
        server.quit()
        print("🎯 تم إرسال إشعار الحجز بنجاح للموبايل!")
    except Exception as e:
        print(f"❌ خطأ أثناء إرسال الإشعار: {e}")

# ==========================================
# 🌟 الواجهة الرسومية الكاملة المحدثة بحل التقويم العربي
# ==========================================
@app.get("/", response_class=HTMLResponse)
def client_interface():
    logo_url = "/static/logo.jpg"
    
    html_content = """
    <!DOCTYPE html>
    <html lang="ar" dir="rtl">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>مركز فجر الإسلام - حجز صيانة احترافي</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
        <link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700&display=swap" rel="stylesheet">
        
        <!-- مكتبة التقويم الاحترافية لإنهاء مشكلة الكلام المعكوس -->
        <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/flatpickr/dist/flatpickr.min.css">
        <link rel="stylesheet" type="text/css" href="https://cdn.jsdelivr.net/npm/flatpickr/dist/themes/material_blue.css">
        
        <style>
            body {
                margin: 0; padding: 0; font-family: 'Cairo', sans-serif;
                background: linear-gradient(-45deg, #1a237e, #283593, #0097a7, #1565c0);
                background-size: 400% 400%;
                animation: gradientBG 15s ease infinite;
                min-height: 100vh; display: flex; align-items: center; justify-content: center;
                padding: 20px 0;
            }
            @keyframes gradientBG {
                0% { background-position: 0% 50%; }
                50% { background-position: 100% 50%; }
                100% { background-position: 0% 50%; }
            }
            .fajr-card {
                background: rgba(255, 255, 255, 0.1); backdrop-filter: blur(15px);
                border-radius: 25px; border: 1px solid rgba(255, 255, 255, 0.2);
                box-shadow: 0 15px 35px rgba(0,0,0,0.3); color: white; overflow: hidden;
            }
            .fajr-header { background: rgba(0, 0, 0, 0.2); padding: 30px; text-align: center; }
            
            .fajr-logo {
                width: 130px; height: 130px; border-radius: 50%;
                object-fit: cover; border: 3px solid #00bcd4;
                margin-bottom: 15px; box-shadow: 0 5px 15px rgba(0, 188, 212, 0.4);
            }
            
            .fajr-header h1 { font-size: 2.2rem; font-weight: 700; color: #00bcd4; margin-top: 5px; }
            .form-section { padding: 40px; }
            .form-control, .form-select {
                background: rgba(255, 255, 255, 0.1); border: 2px solid rgba(255, 255, 255, 0.1);
                border-radius: 12px; color: white; padding: 12px;
            }
            .form-control:focus, .form-select:focus {
                background: rgba(255, 255, 255, 0.2); border-color: #00bcd4; color: white; box-shadow: none;
            }
            
            /* تنسيق حقل التاريخ الجديد ليكون متناسقاً تماماً ومقروءاً بالكامل */
            input#preferred_date {
                background: rgba(255, 255, 255, 0.1) url('data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" fill="white" class="bi bi-calendar" viewBox="0 0 16 16"><path d="M3.5 0a.5.5 0 0 1 .5.5V1h8V.5a.5.5 0 0 1 1 0V1h1a2 2 0 0 1 2 2v11a2 2 0 0 1-2 2H2a2 2 0 0 1-2-2V3a2 2 0 0 1 2-2h1V.5a.5.5 0 0 1 .5-.5zM1 4v10a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1V4H1z"/></svg>') no-repeat left 12px center;
                background-size: 18px;
                cursor: pointer;
                direction: rtl !important;
                text-align: right !important;
            }
            
            .form-select option { background-color: #283593; color: white; }
            .btn-fajr {
                background: linear-gradient(135deg, #00bcd4, #1a237e); color: white; border: none;
                padding: 15px; font-size: 1.2rem; font-weight: 700; border-radius: 12px; width: 100%;
                box-shadow: 0 5px 15px rgba(0, 188, 212, 0.4); cursor: pointer; transition: 0.3s;
            }
            .btn-fajr:hover { transform: scale(1.02); }
            #responseMessage { margin-top: 20px; border-radius: 12px; padding: 15px; font-weight: 600; text-align: center; display: none; }
            
            /* تعديل خط صندوق التقويم ليكون متناسقاً */
            .flatpickr-calendar { font-family: 'Cairo', sans-serif !important; }
        </style>
    </head>
    <body>
        <div class="container" style="max-width: 650px;">
            <div class="fajr-card">
                <div class="fajr-header">
                    <img src=\"""" + logo_url + """\" alt="FGI Logo" class="fajr-logo" onerror="this.style.display='none';">
                    <h1> مركز فجر الإسلام</h1>
                    <p>النظام الذكي لحجز مواعيد الصيانة الفورية</p>
                </div>
                <div class="form-section">
                    <form id="bookingForm">
                        <div class="mb-4">
                            <label class="form-label fw-bold">اسم العميل</label>
                            <input type="text" class="form-control" id="customer_name" required placeholder="أحمد محمد...">
                        </div>
                        <div class="mb-4">
                            <label class="form-label fw-bold">رقم الهاتف</label>
                            <input type="tel" class="form-control" id="customer_phone" required placeholder="01xxxxxxxxx">
                        </div>
                        <div class="row">
                            <div class="col-md-6 mb-4">
                                <label class="form-label fw-bold">ماركة الجهاز</label>
                                <input type="text" class="form-control" id="device_brand" required placeholder="Samsung...">
                            </div>
                            <div class="col-md-6 mb-4">
                                <label class="form-label fw-bold">موديل الجهاز</label>
                                <input type="text" class="form-control" id="device_model" required placeholder="A54...">
                            </div>
                        </div>
                        <div class="mb-4">
                            <label class="form-label fw-bold">وصف العطل</label>
                            <textarea class="form-control" id="issue_description" rows="3" required placeholder="تغيير شاشة..."></textarea>
                        </div>
                        <div class="row">
                            <div class="col-md-6 mb-4">
                                <label class="form-label fw-bold">الموعد المفضل</label>
                                <!-- تم تحويله إلى حقل نصي عادي لمنع قلب الحروف واعتراض المتصفح -->
                                <input type="text" class="form-control" id="preferred_date" required placeholder="اختر التاريخ من التقويم...">
                            </div>
                            <div class="col-md-6 mb-4">
                                <label class="form-label fw-bold">طريقة الاستلام</label>
                                <select class="form-select" id="delivery_method">
                                    <option value="shop">تشريفنا في المركز 🏬</option>
                                    <option value="delivery">طلب مندوب للمنزل 🚚</option>
                                </select>
                            </div>
                        </div>
                        <button type="submit" class="btn-fajr"> حجز طلب الصيانة الآن 🚀</button>
                    </form>
                    <div id="responseMessage" class="alert"></div>
                </div>
            </div>
        </div>

        <!-- ملفات جافا سكريبت الخاصة بالتقويم الاحترافي واللغة العربية -->
        <script src="https://cdn.jsdelivr.net/npm/flatpickr"></script>
        <script src="https://cdn.jsdelivr.net/npm/flatpickr/dist/l10n/ar.js"></script>
        <script>
            // تشغيل التقويم باللغة العربية ومحاذاة ممتازة
            flatpickr("#preferred_date", {
                locale: "ar",
                dateFormat: "Y-m-d",
                minDate: "today",
                disableMobile: "true"
            });

            document.getElementById('bookingForm').addEventListener('submit', async (e) => {
                e.preventDefault();
                const msgDiv = document.getElementById('responseMessage');
                msgDiv.className = "alert alert-info";
                msgDiv.innerText = "جاري معالجة طلبك...";
                msgDiv.style.display = "block";

                const data = {
                    customer_name: document.getElementById('customer_name').value,
                    customer_phone: document.getElementById('customer_phone').value,
                    device_brand: document.getElementById('device_brand').value,
                    device_model: document.getElementById('device_model').value,
                    issue_description: document.getElementById('issue_description').value,
                    preferred_date: document.getElementById('preferred_date').value,
                    delivery_method: document.getElementById('delivery_method').value
                };

                try {
                    const response = await fetch('/requests/create', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify(data)
                    });
                    
                    if(response.ok) {
                        msgDiv.className = "alert alert-success";
                        msgDiv.innerHTML = "🎉 <b>تم الحجز بنجاح يا فندم!</b><br>تم إشعار مهندس الصيانة وسنتواصل معك فوراً.";
                        document.getElementById('bookingForm').reset();
                    }
                } catch (err) {
                    msgDiv.className = "alert alert-danger";
                    msgDiv.innerText = "❌ حدث خطأ في الشبكة.";
                }
            });
        </script>
    </body>
    </html>
    """
    return html_content

# ==========================================
# ⚙️ العمليات (APIs)
# ==========================================
@app.post("/requests/create", response_model=MaintenanceRequest)
def create_maintenance_request(request: MaintenanceRequest, session: Session = Depends(get_session)):
    session.add(request)
    session.commit()
    session.refresh(request)
    
    send_instant_email_notification(request)
    return request