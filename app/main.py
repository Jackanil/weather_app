from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
import requests
import os
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("OPENWEATHER_API_KEY")
from app.db import engine, SessionLocal, Base
from app.models import WeatherQuery
BASE_URL = "http://api.openweathermap.org/data/2.5/weather"
app = FastAPI(title="Real-Time Weather App")

app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

# Ensure DB tables exist on startup
Base.metadata.create_all(bind=engine)

@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "weather": None, "error": None}
    )

@app.post("/weather", response_class=HTMLResponse)
def get_weather(request: Request, city: str = Form(...)):
    params = {
        "q": city,
        "appid": API_KEY,
        "units": "metric"
    }

    response = requests.get(BASE_URL, params=params)

    if response.status_code != 200:
        return templates.TemplateResponse(
            "index.html",
            {"request": request, "weather": None, "error": "City not found"}
        )

    data = response.json()

    weather_data = {
        "city": data["name"],
        "temperature": data["main"]["temp"],
        "description": data["weather"][0]["description"].title(),
        "humidity": data["main"]["humidity"],
        "wind_speed": data["wind"]["speed"]
    }

    # persist query to DB (best-effort)
    try:
        db = SessionLocal()
        entry = WeatherQuery(
            city=weather_data["city"],
            temperature=weather_data["temperature"],
            description=weather_data["description"],
            humidity=weather_data["humidity"],
            wind_speed=weather_data["wind_speed"]
        )
        db.add(entry)
        db.commit()
        db.refresh(entry)
    except Exception:
        # don't block the response if DB write fails
        pass
    finally:
        try:
            db.close()
        except Exception:
            pass

    return templates.TemplateResponse(
        "index.html",
        {"request": request, "weather": weather_data, "error": None}
    )
