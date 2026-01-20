from fastapi import FastAPI, UploadFile, File, Form
import pandas as pd
import smtplib
from email.message import EmailMessage
import os
from topsis_harshita_102303491 import topsis      # your package

app = FastAPI()

# ---------- EMAIL CONFIG ----------
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SENDER_EMAIL = "your_email@gmail.com"
SENDER_PASSWORD = "your_app_password"  # Gmail App Password


def send_email(receiver_email, attachment_path):
    msg = EmailMessage()
    msg["Subject"] = "TOPSIS Result"
    msg["From"] = SENDER_EMAIL
    msg["To"] = receiver_email
    msg.set_content("Attached is your TOPSIS result file.")

    with open(attachment_path, "rb") as f:
        file_data = f.read()
        file_name = os.path.basename(attachment_path)

    msg.add_attachment(
        file_data,
        maintype="application",
        subtype="octet-stream",
        filename=file_name
    )

    with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.send_message(msg)


@app.post("/topsis")
async def run_topsis(
    file: UploadFile = File(...),
    weights: str = Form(...),
    impacts: str = Form(...),
    email: str = Form(...)
):
    # Save input file
    input_path = f"uploads/{file.filename}"
    os.makedirs("uploads", exist_ok=True)

    with open(input_path, "wb") as f:
        f.write(await file.read())

    # Prepare output file
    output_path = f"outputs/result_{file.filename}"
    os.makedirs("outputs", exist_ok=True)

    # Convert weights & impacts
    weight_list = list(map(float, weights.split(",")))
    impact_list = impacts.split(",")

    # Run TOPSIS
    topsis(
        input_path,
        weight_list,
        impact_list,
        output_path
    )

    # Send result on email
    send_email(email, output_path)

    return {
        "status": "Success",
        "message": "TOPSIS result sent to email"
    }
