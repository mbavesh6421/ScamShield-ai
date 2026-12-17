"""Synthetic Indian-context SMS (template-based). Split by TEMPLATE so test patterns are unseen."""
import random, pandas as pd
BANKS = ["SBI","HDFC","ICICI","Axis Bank","PNB","Kotak","Canara Bank"]
BAD = ["sbi-kyc-update.xyz","hdfc-verify.top","upi-reward.info","bit.ly/3xKyc9","tinyurl.com/claim-ref","paytm-cashback.click","india-post-fee.top"]
GOOD = ["sbi.co.in","hdfcbank.com","icicibank.com"]
SCAM = [
 "Dear customer, your {bank} account will be blocked today. Update KYC immediately: {bad}",
 "URGENT: {bank} KYC expired. Click {bad} to avoid account suspension",
 "Your {bank} net banking is deactivated. Verify PAN now {bad}",
 "Congratulations! You won Rs {amt} in UPI lucky draw. Claim reward: {bad}",
 "You have received cashback Rs {amt}. Enter UPI PIN to accept: {bad}",
 "Share the OTP {otp} to confirm your refund of Rs {amt}",
 "Hi, I am from {bank} support. Please tell me the OTP you just received to stop the debit",
 "Your electricity connection will be cut tonight 9:30pm. Pay pending bill call 98{ph} immediately",
 "Earn Rs {amt} daily working from home! Just like YouTube videos. WhatsApp 91{ph}",
 "India Post: parcel held, pay Rs 25 redelivery fee at {bad}",
 "Your SIM will be blocked in 24 hrs. Complete e-KYC: {bad} or call 70{ph}",
 "Income tax refund Rs {amt} approved. Submit bank details here {bad}",
 "Dear user your {bank} credit card reward points Rs {amt} expire today. Redeem {bad}",
 "Part time job offer, pay Rs {amt} per task. Contact Telegram @hr{ph} now",
 "Loan approved Rs {amt} no documents! Pay processing fee {bad}",
 "Your Aadhaar is linked to illegal activity. CBI officer will call. Do not disconnect, pay fine {bad}",
]
HAM = [
 "{otp} is your OTP for {bank} login. Do not share it with anyone. -{bank}",
 "Rs {amt} debited from A/c XX{ac} on 12-Oct. If not you, call 1800 1234 or visit {good}",
 "Rs {amt} credited to your A/c XX{ac} by salary. Avl bal Rs {amt}. -{bank}",
 "Your Swiggy order is out for delivery. Delivery partner will reach in 10 mins",
 "Your {bank} credit card statement is generated. Pay by 5th Nov. View at {good}",
 "Mom, I reached the hostel. Will call after dinner",
 "Reminder: your electricity bill of Rs {amt} is due on 20th. Pay via official app",
 "Your train PNR 4{ac}12 is confirmed. Coach S3 seat 45. Happy journey",
 "Hi, are we meeting for the project review at 4pm today? Bring the Java files",
 "Your Amazon package will arrive tomorrow. Track in the app. Do not share OTP with delivery staff",
 "Thank you for visiting. Your appointment is on Friday 10am at the clinic",
 "{otp} is the OTP for your UPI registration. Valid for 10 mins. Never share it. -{bank}",
 "Your recharge of Rs {amt} was successful. Validity 28 days. Thank you",
 "Cab booked. Driver Ramesh arriving in 4 min, OTP {otp}. Share only with the driver",
 "Dear student, your exam hall ticket is available on the college portal",
 "Your {bank} FD of Rs {amt} matures on 30 Nov. Visit branch or {good}",
]
def _fill(t, r):
    return t.format(bank=r.choice(BANKS), bad=r.choice(BAD), good=r.choice(GOOD), amt=r.choice(["499","1,500","5000","25,000","49,999","2.5 lakh"]),
                    otp=r.randint(100000,999999), ph=r.randint(10000000,99999999), ac=r.randint(1000,9999))
def generate(n_per=25, seed=1, holdout=0.25):
    r = random.Random(seed); rows = []
    for y, T in [(1, SCAM), (0, HAM)]:
        ids = list(range(len(T))); r.shuffle(ids); test_ids = set(ids[:max(2, int(len(T)*holdout))])
        for i, t in enumerate(T):
            for _ in range(n_per): rows.append(dict(text=_fill(t, r), y=y, split='test' if i in test_ids else 'train', tid=f"{y}-{i}"))
    return pd.DataFrame(rows)
