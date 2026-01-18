import os
from dotenv import load_dotenv

from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    ContextTypes,
    MessageHandler,
    CommandHandler,
    filters,
)

from rag_pipeline_secure import SafeRAG


# ---------------------------
# Load env
# ---------------------------

load_dotenv()
TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")


# ---------------------------
# RAG
# ---------------------------

rag_chain = SafeRAG(
    use_pre_prompt_filter=True,
    use_post_check=True,
)


# ---------------------------
# Telegram handlers
# ---------------------------

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Hi! Ask me anything from the Void Saga knowledge base."
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.message.text
    await update.message.reply_text("🔎 Searching...")

    try:
        result = rag_chain.ask(query)
        await update.message.reply_text(result["answer"])
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {e}")


# ---------------------------
# Main
# ---------------------------

def main():
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("🤖 Telegram RAG bot running...")
    app.run_polling()


if __name__ == "__main__":
    main()
