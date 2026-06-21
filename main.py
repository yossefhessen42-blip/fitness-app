from fastapi import FastAPI
import google.generativeai as genai
import json
import base64
import io
from PIL import Image

# حط مفتاح الـ API بتاعك هنا بين علامات التنصيص
genai.configure(api_key="YOUR_API_KEY_HERE")
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from app_data import CUSTOM_PLANS

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class UserData(BaseModel):
    weight: float
    height: float
    goal: str 

@app.post("/generate-plan")
def generate_user_plan(user: UserData):
    # جلب تفاصيل النظام المختار (لو مش موجود يختار المبتدئ كافتراضي)
    plan_details = CUSTOM_PLANS.get(user.goal, CUSTOM_PLANS["beginner_gain"])
    
    # حساب السعرات بناءً على المعامل الخاص بكل نظام
    base_calories = int(user.weight * plan_details["multiplier"])
    
    # إضافة أو طرح سعرات بناءً على الهدف (تضخيم أو تنشيف)
    if "gain" in user.goal:
        calculated_calories = base_calories + 300 
    else:
        calculated_calories = base_calories - 500 

    return {
        "status": "success",
        "calories": calculated_calories,
        "title": plan_details["title"],
        "program": plan_details["days"]
    }
    # ضيف الكود ده في آخر ملف main.py

# قاعدة بيانات وهمية مؤقتة لتخزين رصيد العميل
user_db = {
    "user_1": {"credits": 5}
}

class FoodImage(BaseModel):
    image_base64: str  # الصورة اللي العميل هيرفعها
    user_id: str = "user_1"

@app.post("/scan-food")
def scan_food(data: FoodImage):
    user = user_db.get(data.user_id)
    
    # 1. لو رصيده خلص، نطلعله رسالة الدفع
    if user["credits"] <= 0:
        return {
            "status": "out_of_credits",
            "message": "انتهت محاولاتك المجانية! يرجى الاشتراك بـ 2$ شهرياً (100 جنيه) لفتح الميزة بلا حدود."
        }
    
    # 2. لو لسه معاه رصيد، ننقص محاولة ونحلل الأكل
    user["credits"] -= 1
    
    # (هنا بنستخدم محاكي مؤقت بدل ما نعطل نفسنا، بيرجع داتا عشوائية ذكية)
    import random
    foods_mock = [
        {"name": "صدر دجاج مشوي مع أرز", "calories": 450, "protein": "40g", "carbs": "45g", "fats": "10g"},
        {"name": "طبق سلطة خضراء مع تونة", "calories": 250, "protein": "25g", "carbs": "10g", "fats": "12g"},
        {"name": "شريحة لحم ستيك مع بطاطس", "calories": 600, "protein": "50g", "carbs": "30g", "fats": "25g"}
    ]
    result = random.choice(foods_mock)

    return {
        "status": "success",
        "remaining_credits": user["credits"],
        "food_details": result
    }
    # 1. مسار وهمي لتوليد رابط الدفع (هيتغير بعدين برابط Paymob الحقيقي)
@app.get("/get-payment-link")
def get_payment_link():
    return {
        "status": "success",
        "payment_url": "#simulated-paymob", # ده الرابط اللي العميل هيروحله
        "amount": "100 EGP"
    }

# 2. مسار تفعيل الاشتراك بعد ما الدفع ينجح
class PaymentConfirm(BaseModel):
    user_id: str = "user_1"

@app.post("/confirm-payment")
def confirm_payment(data: PaymentConfirm):
    user = user_db.get(data.user_id)
    if user:
        # بنديله رقم كبير جداً كأنه اشتراك غير محدود
        user["credits"] = 9999 
        return {"status": "success", "message": "تم تفعيل الاشتراك البريميوم بنجاح! 🎉"}
    return {"status": "error", "message": "المستخدم غير موجود"}