"""
BLACK HAT ACADEMY - BOT DE RECLUTAMIENTO PROFESIONAL
Versión: 1.0
"""

import json
import os
import logging
import sqlite3
import random
import string
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler, filters,
    ContextTypes, ConversationHandler, CallbackQueryHandler
)

# ═══════════════════════════════════════════════════════════════
# ⚙️ CONFIGURACIÓN - CÁMBIALO ANTES DE SUBIR
# ═══════════════════════════════════════════════════════════════

TOKEN = "8836818648:AAEIRBI17TobaFHCA1UqHHbjB-WmLqAiQOs"               # ← De @BotFather
TU_CHAT_ID = -1004478203521                 # ← Tu ID (userinfobot)
TU_USERNAME = "@Gengiskan0000"           # ← Tu usuario Telegram
ENLACE_BLACK_HAT = "https://t.me/+b0BSHJPZeVQwZWIx"  # ← Link grupo privado

# ═══════════════════════════════════════════════════════════════
# 💼 ÁREAS DE TRABAJO (las 10 que mencionaste)
# ═══════════════════════════════════════════════════════════════

AREAS_TRABAJO = [
    {
        "id": "lowing",
        "nombre": "🎣 Lowing Templates",
        "descripcion": "Diseño de plantillas de phishing personalizadas para campañas de captación"
    },
    {
        "id": "ubicacion",
        "nombre": "📍 Captación de Ubicación",
        "descripcion": "Generación de URLs con geolocalización para tracking de objetivos"
    },
    {
        "id": "pdf",
        "nombre": "📄 PDF Personalizado",
        "descripcion": "Creación de documentos PDF con redireccionamiento a páginas de phishing o google play falso"
    },
    {
        "id": "bodegas",
        "nombre": "🏦 Bodegas de Retiro",
        "descripcion": "Gestión de infraestructura física para recogida de capital"
    },
    {
        "id": "pagos",
        "nombre": "💳 Pasarelas de Pago",
        "descripcion": "Implementación de links de pago y bodegas de respaldo financiero"
    },
    {
        "id": "numeros",
        "nombre": "📱 Generador de Números",
        "descripcion": "Generación masiva de números aleatorios (1,000 - 10,000) 60% válidos, ideales para spam"
    },
    {
        "id": "voip",
        "nombre": "📞 Servicio VoIP",
        "descripcion": "Telefonía anónima con enrutamiento, desvío y enmascaramiento de llamadas"
    },
    {
        "id": "sims",
        "nombre": "🎁 Alquiler de SIMs",
        "descripcion": "Donación y alquiler de líneas SIM. Ganas puntos por cada SIM operativa y subes de nivel más rápido. No registres sim card que tengan cuentas registradas si no quieres perderla"
    },
    {
        "id": "documentos",
        "nombre": "📑 Modificación de Documentos",
        "descripcion": "Modificación ID, Pasaporte, documento de conducir, Elaboración de plantillas falsas, identidades sintéticas y documentación corporativa"
    },
    {
        "id": "facturas",
        "nombre": "🧾 Recibos, Facturas y extractos bancarios",
        "descripcion": "Generación de facturas pagadas falsas para verificación patrimonial y auditorías"
    }
]

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

# Estados del formulario
ALIAS, AREA, CORREO = range(3)


# ═══════════════════════════════════════════════════════════════
# 🗄️ BASE DE DATOS
# ═══════════════════════════════════════════════════════════════

def init_db():
    conn = sqlite3.connect("bh_academy.db")
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS miembros (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            alias TEXT UNIQUE,
            user_id INTEGER UNIQUE,
            username TEXT,
            area TEXT,
            area_id TEXT,
            correo TEXT,
            fecha_registro TIMESTAMP,
            nivel INTEGER DEFAULT 0,
            puntos INTEGER DEFAULT 0,
            sims_activas INTEGER DEFAULT 0,
            ip TEXT DEFAULT '',
            user_agent TEXT DEFAULT ''
        )
    """)
    conn.commit()
    conn.close()


def registrar_miembro(datos):
    conn = sqlite3.connect("bh_academy.db")
    c = conn.cursor()
    try:
        c.execute("""
            INSERT INTO miembros (alias, user_id, username, area, area_id, correo, fecha_registro, nivel, puntos)
            VALUES (?, ?, ?, ?, ?, ?, ?, 0, 10)
        """, (
            datos["alias"], datos["user_id"], datos["username"],
            datos["area"], datos["area_id"],
            datos["correo"], datos["fecha"]
        ))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


def obtener_stats():
    conn = sqlite3.connect("bh_academy.db")
    c = conn.cursor()
    c.execute("SELECT COUNT(*) FROM miembros")
    total = c.fetchone()[0]
    c.execute("SELECT area, COUNT(*) FROM miembros GROUP BY area ORDER BY COUNT(*) DESC")
    stats = c.fetchall()
    c.execute("SELECT alias, area, puntos, nivel, fecha_registro FROM miembros ORDER BY puntos DESC LIMIT 10")
    top = c.fetchall()
    conn.close()
    return total, stats, top


# ═══════════════════════════════════════════════════════════════
# 🚀 START - ENTRADA PROFESIONAL
# ═══════════════════════════════════════════════════════════════

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    mensaje = (
        "╔════════════════════════════════════════╗\n"
        "║     🔥 BLACK HAT ACADEMY 🔥            ║\n"
        "╚════════════════════════════════════════╝\n\n"
        "Bienvenido al mundo subterráneo en anonimato.\n\n"
        "⚠️ ADVERTENCIA:\n"
        "Si no sabes lo que estás haciendo, DEVUÉLVETE.\n"
        "Aquí solo aceptamos gente real, decidida\n"
        "y con hambre de crecimiento.\n\n"
        "⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯\n"
        "NUESTRA FILOSOFÍA:\n\n"
        "✅ El que más trabaja → más gana\n"
        "✅ El que más estudia → más asciende\n"
        "✅ El que más se sacrifica → más beneficios tiene\n\n"
        "La lealtad se recompensa. El conocimiento te\n"
        "hace valioso. Cada nivel superado te acerca\n"
        "a la cima.\n\n"
        "Aquí te damos:\n"
        "🛡️ Protección total\n"
        "🔧 Herramientas profesionales\n"
        "📚 Capacitación continua\n"
        "🏆 Sistema de méritos y ascensos\n\n"
        "⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯\n"
        "¿Estás listo para comenzar?"
    )

    teclado = [
        [InlineKeyboardButton("✅ QUIERO COMENZAR", callback_data="continuar")],
        [InlineKeyboardButton("❌ SALIR", callback_data="salir")],
    ]
    markup = InlineKeyboardMarkup(teclado)

    if update.message:
        await update.message.reply_text(mensaje, parse_mode="Markdown", reply_markup=markup)
    else:
        await update.callback_query.edit_message_text(mensaje, parse_mode="Markdown", reply_markup=markup)


async def manejar_inicio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "salir":
        await query.edit_message_text(
            "👋 Has salido. Si cambias de opinión, escribe /start",
            parse_mode="Markdown"
        )
        return ConversationHandler.END

    if query.data == "continuar":
        await query.edit_message_text(
            "📝 PASO 1/3 — IDENTIFICACIÓN\n\n"
            "¿Cuál es tu alias de guerra?\n"
            "⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯\n"
            "⚠️ Nadie usa su nombre real aquí.\n"
            "Elige un alias que te represente.",
            parse_mode="Markdown"
        )
        return ALIAS


# ═══════════════════════════════════════════════════════════════
# 📋 FORMULARIO DE REGISTRO
# ═══════════════════════════════════════════════════════════════

async def paso_alias(update: Update, context: ContextTypes.DEFAULT_TYPE):
    alias = update.message.text.strip()
    if len(alias) < 3:
        await update.message.reply_text("❌ El alias debe tener al menos 3 caracteres. Intenta de nuevo:")
        return ALIAS
    context.user_data["alias"] = alias
    context.user_data["user_id"] = update.effective_user.id
    context.user_data["username"] = update.effective_user.username or "Sin username"
    context.user_data["fecha"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Mostrar las 10 áreas de trabajo
    teclado = []
    for area in AREAS_TRABAJO:
        teclado.append([InlineKeyboardButton(area["nombre"], callback_data=f"area_{area['id']}")])

    markup = InlineKeyboardMarkup(teclado)

    await update.message.reply_text(
        f"✅ Bien, {alias}.\n\n"
        "PASO 2/3 — ÁREA DE TRABAJO\n\n"
        "¿En qué área estás interesado en trabajar?\n\n"
        "Elige una opción:",
        parse_mode="Markdown",
        reply_markup=markup
    )
    return AREA


async def paso_area(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    area_id = query.data.replace("area_", "")
    area = next(a for a in AREAS_TRABAJO if a["id"] == area_id)
    context.user_data["area"] = area["nombre"]
    context.user_data["area_id"] = area_id

    await query.edit_message_text(
        f"✅ {area['nombre']}\n\n"
        f"📌 Descripción del área:\n"
        f"{area['descripcion']}\n\n"
        "PASO 3/3 — CONTACTO\n\n"
        "Correo electrónico anónimo obligatorio:\n"
        "⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯\n"
        "Usa ProtonMail.\n"
        "🔴 NUNCA uses Gmail, Hotmail o Outlook.",
        parse_mode="Markdown"
    )
    return CORREO


async def paso_correo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    correo = update.message.text.strip().lower()

    # Validación: solo correos con @ y que tengan punto
    if "@" not in correo or "." not in correo:
        await update.message.reply_text(
            "❌ Correo inválido. Usa un correo anónimo:\n"
            "Ejemplo: sombra666@protonmail.com"
        )
        return CORREO

    context.user_data["correo"] = correo

    # Intentar registrar
    registrado = registrar_miembro(context.user_data)

    if not registrado:
        await update.message.reply_text(
            "❌ Ya existe un miembro con ese alias o usuario.\n"
            "Usa /start para intentar con otro alias."
        )
        return ConversationHandler.END

    # Obtener stats actualizados
    total, _, _ = obtener_stats()

    # ─── MENSAJE AL RECLUTA ───────────────────────────────
    mensaje_recluta = (
        "╔════════════════════════════════════════╗\n"
        "║     ✅ REGISTRO COMPLETADO ✅           ║\n"
        "╚════════════════════════════════════════╝\n\n"
        f"👤 Alias: {context.user_data['alias']}\n"
        f"💼 Área: {context.user_data['area']}\n"
        f"🆔 Miembro # {total}\n"
        f"⭐ Puntos iniciales: 10\n"
        f"📊 Nivel: 0 - Prueba\n\n"
        "⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯\n\n"
        "🔗 ÚNETE A BLACK HAT ACADEMY:\n"
        f"{ENLACE_BLACK_HAT}\n\n"
        "⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯\n"
        "📌 SIGUIENTES PASOS:\n"
        "1. Entra al grupo privado\n"
        "2. Un operador te dará la bienvenida\n"
        "3. Cuando se apruebe que eres apto para estar aquí\n"
        "4. Serás ascendido de grupo\n"
        "5. Revisa el sistema de niveles\n\n"
        "🏆 RECUERDA:\n"
        "El que más trabaja → más gana\n"
        "El que más estudia → más asciende\n"
        "La lealtad se recompensa.\n\n"
        "Somos una familia y somos unidos."
    )

    await update.message.reply_text(mensaje_recluta, parse_mode="Markdown", disable_web_page_preview=True)

    # ─── MENSAJE A TI (el líder) ──────────────────────────
    mensaje_ti = (
        "🚨 NUEVO MIEMBRO — BLACK HAT ACADEMY 🚨\n"
        "⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯\n\n"
        f"👤 Alias: {context.user_data['alias']}\n"
        f"💼 Área: {context.user_data['area']}\n"
        f"📧 Correo: {correo}\n"
        f"🆔 User: @{context.user_data['username']}\n"
        f"🔢 ID: {context.user_data['user_id']}\n"
        f"📊 Miembro #: {total}\n"
        f"⭐ Puntos: 10 (bienvenida)\n"
        f"📅 Registro: {context.user_data['fecha']}\n\n"
        "⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯\n"
        "📋 Usa /panel para gestionar miembros"
    )

    await context.bot.send_message(chat_id=TU_CHAT_ID, text=mensaje_ti, parse_mode="Markdown")

    logger.info(f"🚨 Nuevo miembro #{total}: {context.user_data['alias']}")
    return ConversationHandler.END


async def cancelar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "❌ Operación cancelada. /start para reiniciar.",
        parse_mode="Markdown"
    )
    return ConversationHandler.END


# ═══════════════════════════════════════════════════════════════
# 📊 SISTEMA DE NIVELES
# ═══════════════════════════════════════════════════════════════

async def niveles(update: Update, context: ContextTypes.DEFAULT_TYPE):
    texto = (
        "🏆 SISTEMA DE NIVELES — BLACK HAT ACADEMY\n\n"
        "Cada nivel desbloquea herramientas, información\n"
        "y beneficios exclusivos.\n\n"
        "⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯\n"
        "📊 NIVELES:\n\n"
        "🔹 Nivel 0 — Recluta (0-50 pts)\n"
        "   Acceso al grupo general.\n"
        "   Sin mando sobre operadores.\n\n"
        "🔹 Nivel 1 — Aprendiz (51-150 pts)\n"
        "   + Tutoriales básicos + herramientas iniciales\n"
        "   Sin mando sobre operadores.\n\n"
        "🔹 Nivel 2 — Operador (151-350 pts)\n"
        "   + Plantillas premium + soporte directo\n"
        "   Sin mando sobre operadores.\n\n"
        "🔹 Nivel 3 — Ejecutor (351-700 pts)\n"
        "   + Acceso a bodegas + VoIP privado\n"
        "   + Mando de 1 a 2 operadores bajo su responsabilidad.\n\n"
        "🔹 Nivel 4 — Coordinador (701-1200 pts)\n"
        "   + Gestión de equipos + comisiones mayores\n"
        "   + Mando de hasta 5 operadores bajo su responsabilidad.\n\n"
        "🔹 Nivel 5 — Maestro (1201-2000 pts)\n"
        "   + Herramientas custom + asesoría directa\n"
        "   + Administra y supervisa a varios coordinadores (Nivel 4) y sus equipos.\n\n"
        "🔹 Nivel VIP — Élite (2000+ pts)\n"
        "   + Acceso total + beneficios exclusivos\n"
        "   + Solo para quienes se han adaptado bien, han demostrado\n"
        "     confianza mutua y mostrado fidelidad comprobada en todo momento.\n"
        "   + Sin límite de mando — acceso directo a la cúpula.\n\n"
        "⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯\n"
        "⭐ ¿CÓMO GANAR PUNTOS?\n\n"
        "• Registrar SIM activa → +5 pts cada una\n"
        "• Completar campaña → +25 pts\n"
        "• Reclutar nuevo miembro → +25 pts\n"
        "• Entregar trabajo a tiempo, según tus metas → +15 pts\n"
        "• Capacitar a otros → +25 pts\n\n"
        "⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯⎯\n"
        "💀 El que más trabaja → más asciende.\n"
        "La lealtad se recompensa."
    )
    await update.message.reply_text(texto, parse_mode="Markdown")


# ═══════════════════════════════════════════════════════════════
# 📢 MENSAJE DEL GRUPO — NO MENDIGAR
# ═══════════════════════════════════════════════════════════════

async def grupo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Envía el mensaje de reglas del grupo al chat actual."""
    mensaje = (
        "╔════════════════════════════════════════╗\n"
        "║   📢 REGLAS DEL GRUPO — BLACK HAT     ║\n"
        "╚════════════════════════════════════════╝\n\n"
        "⚠️ ESTO NO ES UN GRUPO DE MENDIGOS ⚠️\n\n"
        "Aquí no molestes pidiendo favores o dinero\n"
        "a los demás. Si vienes a mendigar, este no\n"
        "es tu lugar.\n\n"
        "No estamos para regalar nada a nadie.\n"
        "Aquí nadie te debe nada.\n\n"
        "Te estamos dando la oportunidad de:\n"
        "✅ Participar\n"
        "✅ Usar las herramientas\n"
        "✅ Interactuar con nosotros\n"
        "✅ Aprender y crecer\n\n"
        "Si no valoras eso, la puerta está abierta.\n\n"
        "💀 El que más trabaja → más gana.\n"
        "💀 El que más estudia → más asciende.\n"
        "💀 La lealtad se recompensa.\n\n"
        "No somos beneficencia. Somos una unidad.\n"
        "Actúa como tal o vete."
    )
    await update.message.reply_text(mensaje, parse_mode="Markdown")


# ═══════════════════════════════════════════════════════════════
# 📊 PANEL DE CONTROL (SOLO TÚ)
# ═══════════════════════════════════════════════════════════════

async def panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != TU_CHAT_ID:
        await update.message.reply_text("❌ No autorizado.")
        return

    total, stats, top = obtener_stats()

    texto = (
        "╔════════════════════════════════════════╗\n"
        "║   📊 BLACK HAT ACADEMY — PANEL        ║\n"
        "╚════════════════════════════════════════╝\n\n"
        f"👥 Miembros totales: {total}\n\n"
        "📊 Distribución por área:\n"
    )
    for area, count in stats:
        texto += f"  • {area}: {count}\n"

    texto += "\n🏆 Top 10 por puntos:\n"
    for i, (alias, area, puntos, nivel, fecha) in enumerate(top, 1):
        texto += f"{i}. {alias} ({area}) — {puntos} pts — Nivel {nivel}\n"

    teclado = [
        [InlineKeyboardButton("📥 Exportar BD", callback_data="exportar")],
        [InlineKeyboardButton("🔄 Limpiar todo", callback_data="limpiar")],
    ]
    markup = InlineKeyboardMarkup(teclado)

    await update.message.reply_text(texto, parse_mode="Markdown", reply_markup=markup)


async def manejar_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if update.effective_user.id != TU_CHAT_ID:
        return

    if query.data == "exportar":
        conn = sqlite3.connect("bh_academy.db")
        c = conn.cursor()
        c.execute("SELECT * FROM miembros")
        rows = c.fetchall()
        conn.close()

        data = []
        for r in rows:
            data.append({
                "id": r[0], "alias": r[1], "user_id": r[2],
                "username": r[3], "area": r[4], "area_id": r[5],
                "correo": r[6], "fecha": r[7], "nivel": r[8],
                "puntos": r[9], "sims_activas": r[10]
            })

        filename = f"miembros_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        with open(filename, "rb") as f:
            await context.bot.send_document(
                chat_id=TU_CHAT_ID, document=f,
                filename=filename
            )

        os.remove(filename)

        await context.bot.send_message(
            chat_id=TU_CHAT_ID,
            text=f"✅ Exportación completada. {len(data)} miembros."
        )

    elif query.data == "limpiar":
        conn = sqlite3.connect("bh_academy.db")
        c = conn.cursor()
        c.execute("DELETE FROM miembros")
        conn.commit()
        conn.close()
        await context.bot.send_message(chat_id=TU_CHAT_ID, text="🧹 Base de datos limpiada.")


# ═══════════════════════════════════════════════════════════════
# 🚀 MAIN
# ═══════════════════════════════════════════════════════════════

def main():
    init_db()

    app = Application.builder().token(TOKEN).build()

    # Conversation handler
    conv_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(manejar_inicio, pattern="^(continuar|salir)$")],
        states={
            ALIAS: [MessageHandler(filters.TEXT & ~filters.COMMAND, paso_alias)],
            AREA: [CallbackQueryHandler(paso_area, pattern="^area_")],
            CORREO: [MessageHandler(filters.TEXT & ~filters.COMMAND, paso_correo)],
        },
        fallbacks=[CommandHandler("cancelar", cancelar)],
        allow_reentry=True,
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(conv_handler)
    app.add_handler(CommandHandler("niveles", niveles))
    app.add_handler(CommandHandler("grupo", grupo))
    app.add_handler(CommandHandler("panel", panel))
    app.add_handler(CallbackQueryHandler(manejar_panel, pattern="^(exportar|limpiar)$"))

    print("""
    ╔════════════════════════════════════════╗
    ║   🔥 BLACK HAT ACADEMY - ACTIVO       ║
    ║   Bot de reclutamiento profesional     ║
    ╚════════════════════════════════════════╝
    """)
    logger.info("🔥 Black Hat Academy - Bot profesional iniciado")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()