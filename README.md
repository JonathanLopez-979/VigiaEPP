Sistema de Detección de Equipo de Protección Personal (EPP)

Descripción

Detector EPP es un sistema de visión artificial desarrollado en Python que utiliza una cámara web y un modelo de inteligencia artificial YOLO para identificar el uso correcto del equipo de protección personal en entornos de trabajo.

El sistema permite detectar personas, identificar la ausencia de casco y chaleco de seguridad, registrar incidencias y enviar notificaciones mediante Telegram.

Características principales

Detección de personas mediante cámara web.

Identificación de uso y ausencia de casco de seguridad.

Identificación de uso y ausencia de chaleco de seguridad.

Seguimiento de personas mediante ByteTrack.

Registro de incidencias en archivos CSV.

Envío de alertas mediante Telegram.

Dashboard para consultar y visualizar las incidencias registradas.

Tecnologías utilizadas

Python 3.12

YOLO (Ultralytics)

OpenCV

ByteTrack

Streamlit

Pandas

Telegram Bot API

Instalación

Clonar el repositorio:

git clone URL_DEL_REPOSITORIO

Entrar a la carpeta:

cd Sistema_EPP

Crear un entorno virtual:

python -m venv venv

Activar el entorno virtual:

venv\Scripts\activate

Instalar las dependencias:

pip install ultralytics opencv-python numpy pandas streamlit matplotlib requests python-dotenv

Colocar el modelo datasete.pt en la ubicación correspondiente del proyecto.

Configurar el archivo .env con las credenciales necesarias para Telegram.

Ejecución

Para iniciar el sistema de detección:

python sistema_epp.py

Para iniciar el dashboard:

streamlit run app.py

Requisitos

Computadora con Windows.

Python 3.12.

Cámara web.

Conexión a internet para las notificaciones de Telegram.

Autor

Proyecto académico de desarrollo de un sistema de detección de equipo de protección personal mediante visión artificial.
