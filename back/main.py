import os, uuid, json, re
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr, Field
from openpyxl import load_workbook
from pymongo import MongoClient
from pymongo.errors import PyMongoError

load_dotenv(Path(__file__).with_name(".env"))
ROOT = Path(__file__).resolve().parent.parent
DB_FILE = Path(os.getenv("EXCEL_DATABASE_PATH", ROOT / "restaurant_database.xlsx"))
MONGO_URI = os.getenv("MONGODB_URI", "")
MONGO_DB_NAME = os.getenv("MONGODB_DB", "kosewe_restaurant")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
client = None
db = None
mongo_error = None
if MONGO_URI:
    try:
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
        client.admin.command("ping")
        db = client[MONGO_DB_NAME]
    except Exception as exc:
        mongo_error = str(exc)
        client = None
        db = None

gemini_model = None
if GEMINI_API_KEY:
    try:
        from google import genai
        gemini_client = genai.Client(api_key=GEMINI_API_KEY)
        gemini_model = GEMINI_MODEL
    except Exception:
        gemini_client = None
else:
    gemini_client = None

app = FastAPI(title="K'Osewe Ranalo Foods - Restaurant AI Agent", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

def excel_rows(sheet_name):
    if not DB_FILE.exists():
        raise RuntimeError(f"Excel database not found: {DB_FILE}")
    wb = load_workbook(DB_FILE, read_only=True, data_only=True)
    try:
        if sheet_name not in wb.sheetnames: return []
        ws = wb[sheet_name]
        rows = []
        headers = [c.value for c in ws[1]]
        for vals in ws.iter_rows(min_row=2, values_only=True):
            if not any(v is not None for v in vals): continue
            rows.append({str(headers[i]): vals[i] for i in range(min(len(headers), len(vals))) if headers[i]})
        return rows
    finally:
        wb.close()

def mongo_collection(name):
    if db is None:
        raise HTTPException(503, "MongoDB is not connected. Add MONGODB_URI in back/.env and restart the backend.")
    return db[name]

def serializable(doc):
    if isinstance(doc, dict):
        return {k: (str(v) if k == "_id" else serializable(v)) for k,v in doc.items()}
    if isinstance(doc, list): return [serializable(x) for x in doc]
    if hasattr(doc, "isoformat"): return doc.isoformat()
    return doc

def restaurant_context():
    info = {r.get("Field"): r.get("Value") for r in excel_rows("Restaurant_Info")}
    menu = excel_rows("Menu")
    faqs = excel_rows("FAQs")
    return info, menu, faqs

@app.get("/")
def home():
    return {"service":"K'Osewe Ranalo Foods Restaurant AI Agent","status":"running","docs":"/docs"}

@app.get("/health")
def health():
    return {"api":"ok","mongo":"connected" if db is not None else "not_configured_or_unavailable","mongo_error":mongo_error,"gemini":"configured" if gemini_client else "missing_api_key","excel":"available" if DB_FILE.exists() else "missing"}

@app.get("/api/menu")
def menu():
    return excel_rows("Menu")

@app.get("/api/restaurant")
def restaurant():
    info, _, faqs = restaurant_context()
    return {"info":info,"faqs":faqs}

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    session_id: str = "guest"
    name: str = "Guest"
    email: str = "guest@example.com"


@app.post("/chatbot")
def chatbot(req: ChatRequest):
    info, menu_rows, faqs = restaurant_context()

    # Check whether this customer already has a booking conversation.
    chat_col = mongo_collection("chat_sessions") if db is not None else None
    session = chat_col.find_one({"session_id": req.session_id}) if chat_col is not None else {}
    draft = (session or {}).get("booking_draft")

    message = req.message.strip()
    lower = message.lower()

    booking_words = [
        "book table", "book a table", "table booking",
        "reserve table", "reservation", "make a booking",
        "booking for", "want to book", "need a table"
    ]

    is_booking_request = any(word in lower for word in booking_words)

    # Continue an existing booking or start a new one.
    if draft or is_booking_request:

        if db is None:
            return {
                "response": "I'm sorry, table booking is temporarily unavailable. Please try again shortly."
            }

        is_guest = (
            not req.name
            or req.name.strip().lower() == "guest"
            or req.email.strip().lower() == "guest@example.com"
        )

        if not draft:
            people_match = re.search(
                r"(?:for\s+)?(\d+)\s*(?:people|persons|guests|people)?",
                lower
            )

            people = int(people_match.group(1)) if people_match else None

            draft = {
                "people": people,
                "date": "",
                "time": "",
                "phone": "",
                "name": "" if is_guest else req.name,
                "email": "" if is_guest else req.email
            }

            if people is not None and not 1 <= people <= 30:
                return {"response": "Please choose a table for 1 to 30 people."}

            next_field = "date" if people else "people"

        else:
            draft = dict(draft)

            required_fields = ["people", "date", "time", "phone"]
            if is_guest:
                required_fields.extend(["name", "email"])

            next_field = next(
                (field for field in required_fields if not draft.get(field)),
                None
            )

            if next_field is None:
                next_field = "date"

            # Save the customer's latest answer.
            if next_field == "people":
                number_match = re.search(r"\d+", message)
                if not number_match:
                    return {"response": "How many people should I book the table for?"}

                people = int(number_match.group())
                if not 1 <= people <= 30:
                    return {"response": "Please choose a table for 1 to 30 people."}

                draft["people"] = people

            elif next_field == "phone":
                digits = re.sub(r"\D", "", message)
                if len(digits) < 7 or len(digits) > 15:
                    return {"response": "Please enter a valid phone number so the restaurant can contact you."}
                draft["phone"] = message

            elif next_field == "email":
                if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", message):
                    return {"response": "Please enter a valid email address."}
                draft["email"] = message.lower()

            elif next_field == "name":
                if len(message) < 2:
                    return {"response": "Please share your name."}
                draft["name"] = message

            else:
                draft[next_field] = message

        # Determine which detail is still required.
        required_fields = ["people", "date", "time", "phone"]
        if is_guest:
            required_fields.extend(["name", "email"])

        missing = next(
            (field for field in required_fields if not draft.get(field)),
            None
        )

        if missing:
            questions = {
                "people": "How many people should I book the table for?",
                "date": "Certainly! What date would you prefer for your table?",
                "time": "What time would you prefer?",
                "phone": "Please share your contact phone number.",
                "name": "May I have your name for the booking?",
                "email": "What email address should I use for your booking?"
            }

            answer = questions[missing]

            chat_col.update_one(
                {"session_id": req.session_id},
                {
                    "$set": {
                        "session_id": req.session_id,
                        "name": req.name,
                        "email": req.email,
                        "booking_draft": draft,
                        "updated_at": datetime.now(timezone.utc)
                    },
                    "$push": {
                        "messages": {
                            "$each": [
                                {"role": "user", "text": req.message, "at": datetime.now(timezone.utc)},
                                {"role": "assistant", "text": answer, "at": datetime.now(timezone.utc)}
                            ],
                            "$slice": -100
                        }
                    }
                },
                upsert=True
            )

            return {"response": answer}

        # All required information has been collected.
        try:
            booking_result = book_table(
                BookingRequest(
                    name=draft["name"],
                    email=draft["email"],
                    phone=draft["phone"],
                    people=int(draft["people"]),
                    date=draft["date"],
                    time=draft["time"]
                )
            )

            answer = (
                f"Thank you, {draft['name']}! Your table booking request "
                f"for {draft['people']} people on {draft['date']} at "
                f"{draft['time']} has been submitted successfully. "
                f"Your reference number is {booking_result['booking_id']}. "
                f"Status: Pending confirmation. The restaurant will confirm "
                f"your reservation."
            )

            chat_col.update_one(
                {"session_id": req.session_id},
                {
                    "$unset": {"booking_draft": ""},
                    "$set": {"updated_at": datetime.now(timezone.utc)},
                    "$push": {
                        "messages": {
                            "$each": [
                                {"role": "user", "text": req.message, "at": datetime.now(timezone.utc)},
                                {"role": "assistant", "text": answer, "at": datetime.now(timezone.utc)}
                            ],
                            "$slice": -100
                        }
                    }
                },
                upsert=True
            )

            return {
                "response": answer,
                "booking_id": booking_result["booking_id"],
                "status": booking_result["status"]
            }

        except Exception as exc:
            print("BOOKING ERROR:", repr(exc))
            raise HTTPException(500, "I couldn't submit the booking right now. Please try again.")

    # Normal restaurant questions continue through Gemini.
    menu_text = json.dumps(menu_rows, ensure_ascii=False, default=str)
    faq_text = json.dumps(faqs, ensure_ascii=False, default=str)

    system = f"""You are the friendly, capable website assistant for K'Osewe Ranalo Foods in Nairobi, Kenya.
Answer the user's actual question, including general questions, politely and naturally.
For restaurant-specific facts, rely ONLY on this supplied restaurant data.
Never invent prices, current availability, phone/email, hours, policies or delivery status.
If a fact is missing or unverified, say so and offer the next useful step.
Currency is KES. Do not claim to be the official restaurant.
Do not say this is a demo website.
Do not claim a reservation is confirmed unless the booking API confirms it.
Restaurant info: {json.dumps(info, ensure_ascii=False, default=str)}
Menu data: {menu_text}
FAQs: {faq_text}
If the user asks unrelated general knowledge, answer helpfully, but distinguish it from restaurant information.
Keep answers concise and conversational."""

    answer = None

    if gemini_client:
        try:
            result = gemini_client.models.generate_content(
                model=gemini_model,
                contents=system + "\n\nCustomer: " + req.message
            )
            answer = result.text
        except Exception as exc:
            print("GEMINI ERROR:", repr(exc))
            answer = None

    if not answer:
        q = req.message.lower()

        if any(w in q for w in ["menu", "food", "dish", "eat", "serve"]):
            names = [str(x.get("Name")) for x in menu_rows if x.get("Name")]
            answer = "Here are dishes listed in our menu: " + ", ".join(names[:15]) + ". Please confirm today's availability and prices with the restaurant."

        elif any(w in q for w in ["where", "location", "address", "map"]):
            answer = f"Our public listing places K'Osewe Ranalo Foods at {info.get('Address', 'Kimathi Street, Nairobi, Kenya')}. Please verify the exact location before travelling."

        elif any(w in q for w in ["hello", "hi", "hey", "habari"]):
            answer = "Hello! Karibu to K'Osewe Ranalo Foods. I can help with menu information, location, bookings and orders. What would you like to know?"

        else:
            answer = "I can help with restaurant information, menu questions, bookings and orders. What would you like to know?"

    if db is not None:
        try:
            chat_col.update_one(
                {"session_id": req.session_id},
                {
                    "$set": {
                        "session_id": req.session_id,
                        "name": req.name,
                        "email": req.email,
                        "updated_at": datetime.now(timezone.utc)
                    },
                    "$push": {
                        "messages": {
                            "$each": [
                                {"role": "user", "text": req.message, "at": datetime.now(timezone.utc)},
                                {"role": "assistant", "text": answer, "at": datetime.now(timezone.utc)}
                            ],
                            "$slice": -100
                        }
                    }
                },
                upsert=True
            )
        except Exception as exc:
            print("CHAT HISTORY ERROR:", repr(exc))

    return {"response": answer}

class BookingRequest(BaseModel):
    name: str = Field(min_length=2)
    email: EmailStr
    phone: str = ""
    people: int = Field(gt=0, le=30)
    date: str
    time: str
    special_request: str = ""

@app.post("/book-table")
def book_table(req: BookingRequest):
    col = mongo_collection("bookings")
    now = datetime.now(timezone.utc)
    customer = mongo_collection("customers").find_one_and_update(
        {"email":str(req.email).lower()},
        {"$set":{"name":req.name,"email":str(req.email).lower(),"phone":req.phone,"updated_at":now},
         "$setOnInsert":{"created_at":now}},
        upsert=True, return_document=True)
    booking = {"booking_id":"BK-"+uuid.uuid4().hex[:10].upper(),"customer_id":str(customer.get("_id")) if customer else None,
        "name":req.name,"email":str(req.email).lower(),"phone":req.phone,"people":req.people,
        "date":req.date,"time":req.time,"special_request":req.special_request,
        "status":"Pending confirmation","payment_status":"Not configured","created_at":now}
    col.insert_one(booking)
    return {"response":f"Thanks {req.name}! Your table request for {req.people} people on {req.date} at {req.time} has been received. The restaurant must confirm availability. Reference: {booking['booking_id']}","booking_id":booking["booking_id"],"status":booking["status"]}

class OrderRequest(BaseModel):
    session_id: str = "guest"
    name: str = Field(min_length=2)
    email: EmailStr
    phone: str = ""
    items: list[dict]
    notes: str = ""

@app.post("/order")
def place_order(req: OrderRequest):
    if not req.items: raise HTTPException(400,"Your cart is empty.")
    col = mongo_collection("orders")
    now = datetime.now(timezone.utc)
    menu = {str(x.get("Item_ID")):x for x in excel_rows("Menu")}
    normalized=[]; subtotal=0
    for item in req.items:
        name=str(item.get("name","")).strip()
        try: qty=max(1,int(item.get("quantity",1)))
        except Exception: qty=1
        match=next((m for m in menu.values() if str(m.get("Name","")).lower()==name.lower()),None)
        price=match.get("Price_KES") if match else None
        if price is None:
            normalized.append({"name":name,"quantity":qty,"price":None,"price_status":"confirm with restaurant"})
        else:
            line=float(price)*qty; subtotal+=line
            normalized.append({"name":name,"quantity":qty,"price":float(price),"line_total":line})
    order={"order_id":"OR-"+uuid.uuid4().hex[:10].upper(),"name":req.name,"email":str(req.email).lower(),"phone":req.phone,
        "session_id":req.session_id,"items":normalized,"subtotal_kes":subtotal if all(x["price"] is not None for x in normalized) else None,
        "notes":req.notes,"status":"Received - restaurant confirmation required","created_at":now}
    col.insert_one(order)
    mongo_collection("customers").update_one({"email":str(req.email).lower()},
        {"$set":{"name":req.name,"phone":req.phone,"updated_at":now},"$setOnInsert":{"email":str(req.email).lower(),"created_at":now}},upsert=True)
    return {"response":f"Your order request has been saved. Reference: {order['order_id']}. The restaurant needs to confirm availability and final price.","order_id":order["order_id"],"status":order["status"]}


class AuthRequest(BaseModel):
    name: str = "Guest"
    email: EmailStr
    password: str = Field(min_length=6)

@app.post("/register")
def register(req: AuthRequest):
    import hashlib, secrets
    col=mongo_collection("users")
    email=str(req.email).lower()
    if col.find_one({"email":email}): raise HTTPException(409,"An account with this email already exists.")
    salt=secrets.token_hex(16)
    digest=hashlib.pbkdf2_hmac("sha256",req.password.encode(),salt.encode(),180000).hex()
    col.insert_one({"name":req.name,"email":email,"password_salt":salt,"password_hash":digest,"created_at":datetime.now(timezone.utc)})
    return {"status":"success","name":req.name,"email":email}

@app.post("/login")
def login(req: AuthRequest):
    import hashlib, hmac
    col=mongo_collection("users"); email=str(req.email).lower()
    user=col.find_one({"email":email})
    if not user: raise HTTPException(401,"Invalid email or password.")
    digest=hashlib.pbkdf2_hmac("sha256",req.password.encode(),user["password_salt"].encode(),180000).hex()
    if not hmac.compare_digest(digest,user["password_hash"]): raise HTTPException(401,"Invalid email or password.")
    return {"status":"success","name":user.get("name","Guest"),"email":email}

@app.get("/notifications")
def notifications():
    if db is None: return []
    return serializable(list(db.notifications.find().sort("created_at",-1).limit(30)))


@app.post("/payment")
def payment_mode(payload: dict):
    mode=str(payload.get("payment_mode","")).lower()
    if mode == "cash":
        return {"status":"success","message":"Cash payment preference recorded. The restaurant will confirm payment at the venue."}
    raise HTTPException(503,"Online payment is not configured. No payment has been taken.")

@app.post("/cancellation_update")
def cancellation_update(payload: dict):
    col=mongo_collection("cancellations")
    payload["cancellation_id"]="CN-"+uuid.uuid4().hex[:10].upper()
    payload["status"]="Requested"
    payload["created_at"]=datetime.now(timezone.utc)
    col.insert_one(payload)
    return {"status":"success","response":"Cancellation request saved for restaurant review.","cancellation_id":payload["cancellation_id"]}

@app.get("/debug/bookings")
def debug_bookings(email: str):
    col=mongo_collection("bookings")
    return serializable(list(col.find({"email":email.lower()}).sort("created_at",-1).limit(20)))
