from ultralytics import YOLO
import cv2
import csv
import os
from datetime import datetime
import requests
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")


def enviar_telegram(mensaje):
    try:
        url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"

        respuesta = requests.post(
            url,
            data={
                "chat_id": CHAT_ID,
                "text": mensaje
            },
            timeout=10
        )

        datos = respuesta.json()

        if respuesta.ok and datos.get("ok"):
            print("Alerta enviada a Telegram")
        else:
            print("No se pudo enviar la alerta:", datos)

    except requests.RequestException as error:
        print("Error de conexion con Telegram:", error)

from datetime import datetime, timedelta

TIEMPO_ESPERA = timedelta(minutes=5)

ultimas_alertas = {}

modelo = YOLO("datasete.pt")

camara = cv2.VideoCapture(0)

archivo_csv = "incidentes_epp.csv"

if not os.path.exists(archivo_csv):
    with open(archivo_csv, "w", newline="", encoding="utf-8-sig") as archivo:
        escritor = csv.writer(archivo)
        escritor.writerow([
            "ID Persona",
            "Incumplimiento",
            "Fecha",
            "Hora"
        ])

incidentes_anterior = set()

camara.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
camara.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

while True:
    ret, frame = camara.read()

    if not ret:
        print("No se pudo acceder a la camara")
        break

    resultados = modelo.track(
        frame,
        persist=True,
        conf=0.5,
        imgsz=320,
        tracker="bytetrack.yaml",
        verbose=False,
        device="cpu"
    )

    resultado = resultados[0]

    personas = []
    incumplimientos = []

    if resultado.boxes is not None:
        cajas = resultado.boxes

        coordenadas = cajas.xyxy.cpu().tolist()
        clases = cajas.cls.cpu().tolist()

        if cajas.id is not None:
            identificadores = cajas.id.int().cpu().tolist()
        else:
            identificadores = [None] * len(coordenadas)

        for caja, clase, identificador in zip(
            coordenadas, clases, identificadores
        ):
            nombre = modelo.names[int(clase)]

            if nombre == "Person" and identificador is not None:
                personas.append((identificador, caja))

            elif nombre in ["NO-Hardhat", "NO-Safety Vest"]:
                incumplimientos.append((nombre, caja))

    alertas = {}

    for nombre, caja_incumplimiento in incumplimientos:
        x1, y1, x2, y2 = caja_incumplimiento

        centro_x = (x1 + x2) / 2
        centro_y = (y1 + y2) / 2

        candidatos = []

        for identificador, caja_persona in personas:
            px1, py1, px2, py2 = caja_persona

            if px1 <= centro_x <= px2 and py1 <= centro_y <= py2:
                area = (px2 - px1) * (py2 - py1)
                candidatos.append((area, identificador))

        if candidatos:
            candidatos.sort()
            identificador = candidatos[0][1]

            if identificador not in alertas:
                alertas[identificador] = []

            if nombre == "NO-Hardhat":
                mensaje = "FALTA CASCO"
            else:
                mensaje = "FALTA CHALECO"

            if mensaje not in alertas[identificador]:
                alertas[identificador].append(mensaje)

    incidentes_actuales = set()

    for identificador, mensajes in alertas.items():
        for mensaje in mensajes:
            incidente = (identificador, mensaje)
            incidentes_actuales.add(incidente)

            if incidente not in incidentes_anterior:
                ahora = datetime.now()

                with open(
                    archivo_csv,
                    "a",
                    newline="",
                    encoding="utf-8-sig"
                ) as archivo:
                    escritor = csv.writer(archivo)
                    escritor.writerow([
                        identificador,
                        mensaje,
                        ahora.strftime("%d/%m/%Y"),
                        ahora.strftime("%H:%M:%S")
                    ])

                print(
                    f"INCIDENTE: Persona {identificador} - {mensaje}"
                )

                ahora = datetime.now()

                texto_telegram = (
                    " ALERTA DE SEGURIDAD EPP\n\n"
                    f"Persona ID: {identificador}\n"
                    f"Incumplimiento: {mensaje}\n"
                    f"Estado: Incidencia detectada\n"
                    f"Fecha: {ahora.strftime('%d/%m/%Y')}\n"
                    f"Hora: {ahora.strftime('%H:%M:%S')}"
                )

                clave_alerta = (identificador, mensaje)

                if (
                    clave_alerta not in ultimas_alertas
                    or ahora - ultimas_alertas[clave_alerta] >= TIEMPO_ESPERA
                ):
                    enviar_telegram(texto_telegram)
                    ultimas_alertas[clave_alerta] = ahora  
                
    for identificador, caja in personas:

        x1, y1, x2, y2 = map(int, caja)

        mensajes = alertas.get(identificador, [])

        # El recuadro siempre mantiene el mismo color
        color_recuadro = (0, 0, 0)

        if mensajes:
            color_estado = (0, 0, 255)
            texto = " | ".join(mensajes)
        else:
            color_estado = (0, 200, 0)
            texto = "EPP CORRECTO"

        # Dibujar recuadro
        cv2.rectangle(
            frame,
            (x1, y1),
            (x2, y2),
            color_recuadro,
            2
        )

        cv2.circle(
            frame,
            (x1 + 8, max(y1 - 12, 15)),
            6,
            color_estado,
            -1
        )

        cv2.putText(
            frame,
            texto,
            (x1 + 20, max(y1 - 7, 20)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.55,
            color_recuadro,
            2
        )

    incidentes_anterior = incidentes_actuales

    cv2.imshow("Sistema de deteccion de EPP", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camara.release()
cv2.destroyAllWindows()
