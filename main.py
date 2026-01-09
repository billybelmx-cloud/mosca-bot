import os
import gspread
from datetime import datetime
from oauth2client.service_account import ServiceAccountCredentials
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes

# --- CONFIGURACIÓN DEL SISTEMA MOSCA ---
# Pega aquí tu Token de Telegram entre las comillas
TELEGRAM_TOKEN = "8215593777:AAFtYc6V1lDN8n6Etd_bvcBrO6FFtpl4M8I" 

# ID de tu hoja de Google Sheets
SHEET_ID = "1dgdxFl4hQ72uL0zUaWFUZ9RwDjlbEEDFk2Wgnkr3Fws"

# Nombre exacto de tu archivo JSON de la llave
SERVICE_ACCOUNT_FILE = "key_1767984162202.json"

def guardar_en_sheet(lat, lon, alt):
    try:
        # Configurar credenciales
        scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
        creds = ServiceAccountCredentials.from_json_keyfile_name(SERVICE_ACCOUNT_FILE, scope)
        client = gspread.authorize(creds)
        
        # Abrir la hoja
        hoja = client.open_by_key(SHEET_ID).sheet1
        
        # Preparar los datos (6 COLUMNAS: Fecha, Hora, Tipo, Lat, Lon, Alt)
        ahora = datetime.now()
        fila = [
            ahora.strftime("%d/%m/%Y"), 
            ahora.strftime("%H:%M:%S"), 
            "WP_MOSCA", 
            float(lat), 
            float(lon), 
            float(alt)
        ]
        
        # Insertar fila
        hoja.append_row(fila)
        return True
    except Exception as e:
        print(f"❌ Error al guardar en Sheets: {e}")
        return False

async def procesar_coordenadas(update: Update, context: ContextTypes.DEFAULT_TYPE):
    texto = update.message.text
    try:
        # Limpiar espacios y separar por comas
        datos = texto.replace(' ', '').split(',')
        
        if len(datos) == 3:
            lat, lon, alt = datos
            
            # 1. Intentar guardar en Google Sheets
            if guardar_en_sheet(lat, lon, alt):
                # 2. Si se guarda, enviar el MAPA
                await update.message.reply_location(
                    latitude=float(lat), 
                    longitude=float(lon)
                )
                
                # 3. Enviar confirmación de texto
                await update.message.reply_text(
                    f"✅ **SISTEMA MOSCA: REGISTRO OK**\n\n"
                    f"📍 **Lat:** `{lat}`\n"
                    f"📍 **Lon:** `{lon}`\n"
                    f"⛰️ **Alt:** `{alt}m`",
                    parse_mode='Markdown'
                )
            else:
                await update.message.reply_text("❌ Error al conectar con Google Sheets.")
        else:
            await update.message.reply_text("⚠️ Formato incorrecto. Envía: `Lat, Lon, Alt` (Ejemplo: 24.7,-107.3,50)")
            
    except Exception as e:
        print(f"Error procesando mensaje: {e}")
        await update.message.reply_text("❌ Hubo un error al procesar las coordenadas.")

if __name__ == "__main__":
    print("🚀 SISTEMA MOSCA INICIANDO EN GITHUB...")
    
    # Crear el bot
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    
    # Configurar el manejador de mensajes
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, procesar_coordenadas))
    
    # Arrancar
    app.run_polling()
