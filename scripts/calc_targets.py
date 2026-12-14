#!/usr/bin/env python3
"""
حساب BMR / TDEE / السعرات المستهدفة / الماكروز — مع طباعة كل خطوة.

الهدف من طباعة الخطوات إنو المستخدم يشوف من وين إجا الرقم ويقدر يعترض عليه.
الرقم اللي ما بينفهم من وين إجا، ما بينلتزم فيه.

مثال:
    python3 calc_targets.py --weight 75 --height 166 --age 28 --sex m \
        --activity moderate --goal recomp
"""

import argparse
import sys

ACTIVITY = {
    "sedentary": (1.20, "خامل — شغل مكتبي بدون تمرين"),
    "light":     (1.375, "خفيف — تمرين ١-٣ أيام بالأسبوع"),
    "moderate":  (1.55, "متوسط — تمرين ٣-٥ أيام بالأسبوع"),
    "high":      (1.725, "عالي — تمرين ٦-٧ أيام أو شغل بدني"),
    "very_high": (1.90, "عالي جداً — شغل بدني ثقيل + تمرين يومي"),
}

GOAL = {
    "fatloss": (-400, "خسارة دهون", 2.0),
    "recomp":  (-250, "Body Recomposition", 2.2),
    "muscle":  (+250, "بناء عضل", 1.8),
    "maintain": (0,   "ثبات", 1.6),
}

# حدود أمان — تحت هالأرقام لازم إشراف طبي
FLOOR = {"m": 1500, "f": 1200}
MAX_DEFICIT = 750


def mifflin(weight, height, age, sex):
    """Mifflin-St Jeor — أدق معادلة تقديرية للـ BMR بالسكان العامّين."""
    base = 10 * weight + 6.25 * height - 5 * age
    return base + 5 if sex == "m" else base - 161


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--weight", type=float, required=True, help="كغ")
    p.add_argument("--height", type=float, required=True, help="سم")
    p.add_argument("--age", type=int, required=True)
    p.add_argument("--sex", choices=["m", "f"], required=True)
    p.add_argument("--activity", choices=list(ACTIVITY), default="moderate")
    p.add_argument("--goal", choices=list(GOAL), default="recomp")
    p.add_argument("--protein-per-kg", type=float, default=None,
                   help="تجاوز الافتراضي حسب الهدف")
    p.add_argument("--fat-per-kg", type=float, default=0.8)
    a = p.parse_args()

    w, h = a.weight, a.height
    factor, act_label = ACTIVITY[a.activity]
    adjust, goal_label, protein_default = GOAL[a.goal]
    protein_kg = a.protein_per_kg or protein_default

    bmr = mifflin(w, h, a.age, a.sex)
    tdee = bmr * factor
    target = tdee + adjust

    print("=" * 62)
    print("  حساب السعرات والماكروز")
    print("=" * 62)
    print(f"\nالمدخلات: {w} كغ | {h} سم | {a.age} سنة | "
          f"{'ذكر' if a.sex == 'm' else 'أنثى'}")

    print("\n--- الخطوة ١: BMR (Mifflin-St Jeor) ---")
    sign = "+5" if a.sex == "m" else "-161"
    print(f"  (10 × {w}) + (6.25 × {h}) - (5 × {a.age}) {sign}")
    print(f"  = {bmr:.0f} سعرة/يوم  ← استهلاك الجسم بالراحة التامة")

    print(f"\n--- الخطوة ٢: TDEE ---")
    print(f"  مستوى النشاط: {act_label}")
    print(f"  {bmr:.0f} × {factor} = {tdee:.0f} سعرة/يوم")

    print(f"\n--- الخطوة ٣: تعديل الهدف ---")
    print(f"  الهدف: {goal_label}  ({adjust:+d} سعرة)")
    print(f"  {tdee:.0f} {adjust:+d} = {target:.0f} سعرة/يوم")

    # فحوص الأمان
    warnings = []
    floor = FLOOR[a.sex]
    if target < floor:
        warnings.append(
            f"الهدف ({target:.0f}) تحت الحد الأدنى الآمن ({floor} سعرة) — "
            f"لا يُنفَّذ بدون إشراف طبي. ارفع السعرات أو خفّف العجز.")
        target = floor
        print(f"\n  ⚠ رُفع الهدف للحد الأدنى الآمن: {target:.0f} سعرة")
    if adjust < 0 and abs(adjust) > MAX_DEFICIT:
        warnings.append(f"العجز يتجاوز {MAX_DEFICIT} سعرة — غير مستدام.")

    print("\n--- الخطوة ٤: الماكروز (بالترتيب) ---")
    protein_g = protein_kg * w
    protein_kcal = protein_g * 4
    print(f"  ١. بروتين: {protein_kg} غ/كغ × {w} = {protein_g:.0f} غ "
          f"({protein_kcal:.0f} سعرة)")

    fat_g = a.fat_per_kg * w
    fat_kcal = fat_g * 9
    print(f"  ٢. دهون:   {a.fat_per_kg} غ/كغ × {w} = {fat_g:.0f} غ "
          f"({fat_kcal:.0f} سعرة)")

    carb_kcal = target - protein_kcal - fat_kcal
    carb_g = carb_kcal / 4
    print(f"  ٣. كارب:   الباقي = {carb_g:.0f} غ ({carb_kcal:.0f} سعرة)")

    if carb_g < 50:
        warnings.append(
            f"الكارب المتبقّي منخفض جداً ({carb_g:.0f} غ) — "
            f"خفّف البروتين أو الدهون أو ارفع السعرات.")

    # سرعة الخسارة المتوقعة
    if adjust < 0:
        weekly_kg = (abs(adjust) * 7) / 7700
        pct = (weekly_kg / w) * 100
        print(f"\n--- سرعة التغيّر المتوقعة ---")
        print(f"  ~{weekly_kg:.2f} كغ/أسبوع  ({pct:.2f}% من وزن الجسم)")
        if pct > 1.0:
            warnings.append(
                f"سرعة الخسارة ({pct:.2f}%/أسبوع) أعلى من المجال الآمن "
                f"(٠.٥-١%) — بتزيد فقدان الكتلة العضلية.")

    print("\n" + "=" * 62)
    print(f"  الخلاصة: {target:.0f} سعرة | بروتين {protein_g:.0f}غ | "
          f"دهون {fat_g:.0f}غ | كارب {carb_g:.0f}غ")
    print("=" * 62)

    if warnings:
        print("\n⚠ تنبيهات:")
        for wn in warnings:
            print(f"  • {wn}")

    print("\nملاحظة: هالأرقام تقدير بهامش خطأ ±١٠-١٥٪ على الفرد.")
    print("الرقم الحقيقي بيطلع من متابعة تغيّر الوزن على ٢-٣ أسابيع.")
    print("الخطوة الجاية: ابنِ الوجبات من قائمة الأكل المعتمدة حصراً.\n")

    return 0


if __name__ == "__main__":
    sys.exit(main())
